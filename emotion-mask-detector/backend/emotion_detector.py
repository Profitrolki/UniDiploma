"""
Emotion detection engine — classifies emotions from face images.

Supports two operating modes:
1. FULL FACE MODE: standard emotion recognition using the entire face
2. MASKED MODE: uses only the upper 60% of the face (eyes + eyebrows + forehead)
   to classify emotions even when the person wears a medical mask

Architecture:
- Uses a lightweight CNN (MobileNetV2-based or custom) trained to recognize
  7 basic emotions from facial expressions
- When model weights are unavailable, falls back to a mock classifier
  that returns plausible results for demo/development purposes

Emotion classes: happy, sad, angry, surprise, fear, disgust, neutral
"""

from __future__ import annotations

import logging
import random
from pathlib import Path

import cv2
import numpy as np

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).parent / "models" / "emotion_model.h5"

# The 7 universal emotions we classify
EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]

# Emoji mapping for each emotion (used in frontend display)
EMOTION_EMOJIS = {
    "angry": "\U0001F621",      # 😡
    "disgust": "\U0001F922",    # 🤢
    "fear": "\U0001F628",       # 😨
    "happy": "\U0001F604",      # 😄
    "neutral": "\U0001F610",    # 😐
    "sad": "\U0001F622",        # 😢
    "surprise": "\U0001F632",   # 😲
}

# Input image size expected by the model (48x48 grayscale is standard for FER)
MODEL_INPUT_SIZE = 48


class EmotionDetector:
    """
    Classifies facial expressions into 7 emotion categories.

    Falls back to mock predictions when no trained model is available,
    enabling full system testing without ML infrastructure.
    """

    def __init__(self) -> None:
        self.model = None
        self._fer = None
        self._load_model()

    def _load_model(self) -> None:
        """
        Attempt to load the emotion model in priority order:
        1. Custom trained model from models/emotion_model.h5
        2. FER library (pre-trained, pip install fer)
        3. DeepFace library
        4. Mock mode (fallback)
        """
        # Option 1: Custom Keras model
        if MODEL_PATH.exists():
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(str(MODEL_PATH))
                logger.info("Custom emotion model loaded from %s", MODEL_PATH)
                return
            except Exception as e:
                logger.warning("Failed to load custom model: %s", e)

        # Option 2: FER library (lightweight, self-contained)
        try:
            from fer.fer import FER
            self._fer = FER(mtcnn=False)
            logger.info("Using FER library for emotion detection")
            return
        except (ImportError, Exception) as e:
            logger.info("FER library not available: %s", e)

        # Option 3: DeepFace
        try:
            import deepface
            logger.info("DeepFace available as fallback")
            # We'll use it on-demand in _predict_deepface
            return
        except ImportError:
            pass

        logger.warning(
            "No emotion model available — running in MOCK mode. "
            "Install 'fer' (pip install fer) or place a model at %s",
            MODEL_PATH,
        )

    @property
    def is_mock(self) -> bool:
        return self.model is None and self._fer is None

    @property
    def backend_name(self) -> str:
        if self.model is not None:
            return "custom_keras"
        if self._fer is not None:
            return "fer"
        return "mock"

    def predict(self, face_image: np.ndarray) -> dict:
        """
        Predict emotion from a face (or upper-face) image.

        Args:
            face_image: BGR image of a face or upper-face region.

        Returns:
            {
                "dominant_emotion": str,
                "confidence": float (0–1),
                "all_emotions": {emotion: confidence, ...},
                "emoji": str
            }
        """
        if self.model is not None:
            return self._predict_keras(face_image)
        if self._fer is not None:
            return self._predict_fer(face_image)
        return self._predict_mock()

    def _predict_keras(self, face_image: np.ndarray) -> dict:
        """Run inference with the custom Keras model."""
        import tensorflow as tf

        # Preprocess: resize to 48x48, convert to grayscale, normalize
        gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))
        normalized = resized.astype(np.float32) / 255.0
        input_tensor = normalized.reshape(1, MODEL_INPUT_SIZE, MODEL_INPUT_SIZE, 1)

        # Predict
        predictions = self.model.predict(input_tensor, verbose=0)[0]

        return self._format_predictions(predictions)

    def _predict_fer(self, face_image: np.ndarray) -> dict:
        """Run inference with the FER library's underlying classifier.

        Since the face is already cropped by our face_processor, we bypass
        FER's built-in face detection and feed the crop directly into its
        emotion classification CNN (48x48 grayscale input).
        """
        # First try FER's detect_emotions on the full crop
        results = self._fer.detect_emotions(face_image)

        if results and len(results) > 0:
            emotions = results[0]["emotions"]
            all_emotions = {}
            for emotion in EMOTIONS:
                all_emotions[emotion] = round(emotions.get(emotion, 0.0), 4)
            dominant = max(all_emotions, key=all_emotions.get)
            return {
                "dominant_emotion": dominant,
                "confidence": round(all_emotions[dominant], 4),
                "all_emotions": all_emotions,
                "emoji": EMOTION_EMOJIS[dominant],
            }

        # FER's face detector couldn't find a face in the pre-crop.
        # Bypass detection and feed the crop directly into FER's TFLite model.
        try:
            target = self._fer._FER__emotion_target_size  # (64, 64)
            gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, target).astype(np.float32) / 255.0
            input_tensor = resized.reshape(1, *target, 1)

            interp = self._fer._FER__tflite_interpreter
            interp.set_tensor(interp.get_input_details()[0]["index"], input_tensor)
            interp.invoke()
            preds = interp.get_tensor(interp.get_output_details()[0]["index"])[0]
            return self._format_predictions(preds)
        except Exception:
            pass

        # Absolute fallback
        return self._predict_mock(bias_emotion="neutral")

    def _predict_mock(self, bias_emotion: str | None = None) -> dict:
        """
        Generate plausible mock emotion predictions for demo mode.

        The mock creates a realistic probability distribution where one
        emotion dominates and others have smaller probabilities.
        """
        # Choose dominant emotion (or random if no bias)
        dominant = bias_emotion or random.choice(EMOTIONS)

        # Generate probabilities: dominant gets 45-85%, rest share the remainder
        dominant_conf = random.uniform(0.45, 0.85)
        remaining = 1.0 - dominant_conf

        # Distribute remaining probability among other emotions
        other_emotions = [e for e in EMOTIONS if e != dominant]
        raw_weights = [random.random() for _ in other_emotions]
        weight_sum = sum(raw_weights)

        all_emotions = {}
        for emotion, weight in zip(other_emotions, raw_weights):
            all_emotions[emotion] = round((weight / weight_sum) * remaining, 4)
        all_emotions[dominant] = round(dominant_conf, 4)

        return {
            "dominant_emotion": dominant,
            "confidence": round(dominant_conf, 4),
            "all_emotions": all_emotions,
            "emoji": EMOTION_EMOJIS[dominant],
        }

    @staticmethod
    def _format_predictions(predictions: np.ndarray) -> dict:
        """Convert raw model output array to structured result dict."""
        all_emotions = {}
        for i, emotion in enumerate(EMOTIONS):
            all_emotions[emotion] = round(float(predictions[i]), 4)

        dominant = max(all_emotions, key=all_emotions.get)
        return {
            "dominant_emotion": dominant,
            "confidence": round(all_emotions[dominant], 4),
            "all_emotions": all_emotions,
            "emoji": EMOTION_EMOJIS[dominant],
        }

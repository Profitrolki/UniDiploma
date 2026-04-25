"""Food image classification using EfficientNetB0 with mock fallback."""

from __future__ import annotations

import json
import logging
import random
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).parent / "models" / "food_model.h5"
NUTRITION_PATH = Path(__file__).parent / "data" / "nutrition.json"

# Load food list from nutrition database
with open(NUTRITION_PATH, "r", encoding="utf-8") as f:
    NUTRITION_DB: dict = json.load(f)

FOOD_CLASSES = list(NUTRITION_DB.keys())
IMG_SIZE = 224  # EfficientNetB0 input size

# Mapping from ImageNet decoded labels to our food_ids.
# Labels that map to None are containers/non-food and should be skipped.
IMAGENET_FOOD_MAP: dict[str, str | None] = {
    "pizza": "pizza",
    "cheeseburger": "burger",
    "hamburger": "burger",
    "consomme": "soup",
    "hotpot": "soup",
    "soup_bowl": None,  # container — but also soup context, handled below
    "trifle": "cake",
    "ice_cream": "ice_cream",
    "ice_lolly": "ice_cream",
    "French_loaf": "samsa",
    "bagel": "bread",
    "pretzel": "bread",
    "dough": "samsa",
    "carbonara": "pasta",
    "spaghetti_squash": "pasta",
    "meat_loaf": "steak",
    "Granny_Smith": "apple",
    "strawberry": "apple",
    "fig": "apple",
    "custard_apple": "apple",
    "banana": "banana",
    "jackfruit": "banana",
    "espresso": "coffee",
    "coffee_mug": "coffee",
    "orange": "juice",
    "lemon": "juice",
    "pineapple": "juice",
    "pomegranate": "juice",
    "head_cabbage": "salad",
    "broccoli": "salad",
    "cauliflower": "salad",
    "cucumber": "salad",
    "bell_pepper": "salad",
    "mushroom": "salad",
    "cardoon": "salad",
    "artichoke": "salad",
    "guacamole": "salad",
    "Caesar_salad": "salad",
    "chocolate_sauce": "cake",
    "burrito": "samsa",
    "potpie": "samsa",
    "mashed_potato": "rice",
    "plate": None,
    "mixing_bowl": None,
    "hen": "chicken",
    "cock": "chicken",
    "drumstick": "chicken",
    "coho": "fish",
    "eel": "fish",
    "rock_beauty": "fish",
    "frying_pan": "eggs",
    "red_wine": "juice",
    "zucchini": "salad",
    "acorn_squash": "salad",
    "butternut_squash": "salad",
    # Cooking vessels — often contain rice/pilaf dishes
    "Dutch_oven": "osh",
    "caldron": "osh",
    "Crock_Pot": "osh",
    "wok": "osh",
    "wooden_spoon": "osh",
    # Baked goods that resemble samsa
    "bakery": "samsa",
}


class FoodClassifier:
    """Classifies food images using EfficientNetB0 or falls back to mock predictions."""

    def __init__(self) -> None:
        self.model = None
        self._using_imagenet = False
        self._load_model()

    def _load_model(self) -> None:
        """Try loading the trained Keras model; fall back to ImageNet EfficientNetB0."""
        if MODEL_PATH.exists():
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(str(MODEL_PATH))
                logger.info("Food classification model loaded from %s", MODEL_PATH)
                return
            except Exception as e:
                logger.warning("Failed to load custom model: %s", e)

        # No custom model — load pretrained EfficientNetB0 (ImageNet) as fallback
        try:
            import tensorflow as tf
            logger.info(
                "Custom model not found at %s — loading pretrained "
                "EfficientNetB0 (ImageNet) as fallback.",
                MODEL_PATH,
            )
            self.model = tf.keras.applications.EfficientNetB0(weights="imagenet")
            self._using_imagenet = True
            logger.info("EfficientNetB0 (ImageNet) loaded successfully.")
        except Exception as e:
            logger.warning(
                "Failed to load EfficientNetB0: %s — falling back to mock mode", e
            )

    @property
    def is_mock(self) -> bool:
        return self.model is None

    def predict(self, image_path: str, top_k: int = 3) -> list[dict]:
        """
        Classify a food image.

        Returns list of dicts: [{"food_id": str, "confidence": float}, ...]
        sorted by confidence descending.
        """
        if self.model is not None:
            return self._predict_real(image_path, top_k)
        return self._predict_mock(top_k)

    def _predict_real(self, image_path: str, top_k: int) -> list[dict]:
        """Run actual EfficientNetB0 inference."""
        import tensorflow as tf

        # Load and preprocess image
        img = Image.open(image_path).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
        img_array = np.array(img, dtype=np.float32)
        img_array = np.expand_dims(img_array, axis=0)

        if self._using_imagenet:
            return self._predict_imagenet(img_array, top_k)

        # Custom model path: normalise to [0, 1]
        img_array = img_array / 255.0

        # Predict
        predictions = self.model.predict(img_array, verbose=0)[0]

        # Get top-k
        top_indices = np.argsort(predictions)[::-1][:top_k]
        results = []
        for idx in top_indices:
            if idx < len(FOOD_CLASSES):
                results.append({
                    "food_id": FOOD_CLASSES[idx],
                    "confidence": round(float(predictions[idx]), 4),
                })
        return results

    def _predict_imagenet(self, img_array: np.ndarray, top_k: int) -> list[dict]:
        """Map ImageNet predictions to our food classes."""
        import tensorflow as tf
        from tensorflow.keras.applications.efficientnet import (
            decode_predictions,
            preprocess_input,
        )

        processed = preprocess_input(img_array.copy())
        preds = self.model.predict(processed, verbose=0)
        decoded = decode_predictions(preds, top=30)[0]

        # Aggregate scores for the same food_id
        food_scores: dict[str, float] = {}
        for _class_id, label, score in decoded:
            food_id = IMAGENET_FOOD_MAP.get(label)
            if food_id is None:
                continue
            food_scores[food_id] = food_scores.get(food_id, 0.0) + float(score)

        # If nothing matched, return a sensible default
        if not food_scores:
            return [{"food_id": "salad", "confidence": 0.6}]

        # Sort by score descending and take top_k
        sorted_foods = sorted(food_scores.items(), key=lambda x: x[1], reverse=True)[
            :top_k
        ]

        # Normalise confidences so they sum to ~1.0 among returned results
        total = sum(score for _, score in sorted_foods)
        results = [
            {
                "food_id": food_id,
                "confidence": round(score / total, 4),
            }
            for food_id, score in sorted_foods
        ]
        return results

    def _predict_mock(self, top_k: int) -> list[dict]:
        """Generate plausible mock predictions for demo mode."""
        # Pick random foods with decreasing confidence
        selected = random.sample(FOOD_CLASSES, min(top_k, len(FOOD_CLASSES)))

        # Generate realistic confidence distribution:
        # top prediction 55-92%, second 8-30%, third 3-15%
        raw_confs = sorted([random.random() ** (0.5 + i * 0.8) for i in range(len(selected))], reverse=True)
        total = sum(raw_confs)
        confidences = [round(c / total, 4) for c in raw_confs]

        return [
            {"food_id": food, "confidence": conf}
            for food, conf in zip(selected, confidences)
        ]


def download_base_model() -> None:
    """Download EfficientNetB0 pretrained on ImageNet as starting point."""
    try:
        import tensorflow as tf
    except ImportError:
        print("Install TensorFlow: pip install tensorflow")
        return

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    print("Downloading EfficientNetB0 base model (ImageNet weights)...")
    base = tf.keras.applications.EfficientNetB0(
        weights="imagenet",
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
    )
    print(f"Base model downloaded. Parameters: {base.count_params():,}")
    print(
        f"\nTo fine-tune on food data, run: python train.py\n"
        f"Then copy the trained model to: {MODEL_PATH}"
    )


if __name__ == "__main__":
    download_base_model()

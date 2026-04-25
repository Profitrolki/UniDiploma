"""
Face detection and upper-face cropping for masked emotion recognition.

This module handles:
1. Detecting faces in images using MediaPipe or Haar Cascade (fallback)
2. Cropping the upper portion of the face (eyes, eyebrows, forehead)
   to simulate emotion recognition through a medical mask
3. Landmark extraction for precise upper-face isolation

The key insight: emotions can be recognized from the upper face alone
(eyebrows raised = surprise, furrowed = anger, wide eyes = fear, etc.)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

logger = logging.getLogger(__name__)

# Haar cascade path bundled with OpenCV
HAAR_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

# Upper face ratio: we keep the top 60% of the detected face bounding box.
# This isolates forehead + eyebrows + eyes, excluding nose and mouth (mask area).
UPPER_FACE_RATIO = 0.60

# Minimum face size relative to image dimensions to filter noise
MIN_FACE_FRACTION = 0.05


@dataclass
class FaceRegion:
    """Represents a detected face and its upper portion."""
    # Full face bounding box (x, y, w, h) in original image coordinates
    x: int
    y: int
    w: int
    h: int
    # Cropped upper-face image (BGR), ready for emotion classification
    upper_face: np.ndarray
    # Full face image (BGR), used in full-face mode
    full_face: np.ndarray
    # Confidence of face detection (0.0–1.0)
    confidence: float = 1.0


class FaceProcessor:
    """
    Detects faces and extracts the upper-face region for masked emotion recognition.

    Supports two backends:
      - MediaPipe Face Detection (preferred — faster, more accurate)
      - OpenCV Haar Cascade (fallback — no extra dependencies)
    """

    def __init__(self) -> None:
        self._mp_detector = None
        self._haar_cascade = None
        self._backend = "none"
        self._init_detector()

    def _init_detector(self) -> None:
        """Initialize the best available face detection backend."""
        # Try MediaPipe first
        try:
            import mediapipe as mp
            self._mp_detector = mp.solutions.face_detection.FaceDetection(
                model_selection=0,        # 0 = short-range (< 2m), good for webcam
                min_detection_confidence=0.5,
            )
            self._backend = "mediapipe"
            logger.info("Face processor initialized with MediaPipe backend")
            return
        except ImportError:
            logger.info("MediaPipe not available, trying Haar Cascade fallback")

        # Fall back to Haar Cascade
        self._haar_cascade = cv2.CascadeClassifier(HAAR_CASCADE_PATH)
        if self._haar_cascade.empty():
            logger.error("Failed to load Haar Cascade from %s", HAAR_CASCADE_PATH)
        else:
            self._backend = "haar"
            logger.info("Face processor initialized with Haar Cascade backend")

    @property
    def backend_name(self) -> str:
        return self._backend

    def detect_faces(self, image_bgr: np.ndarray, masked_mode: bool = True) -> list[FaceRegion]:
        """
        Detect all faces in an image and extract face regions.

        Args:
            image_bgr: Input image in BGR format (OpenCV default).
            masked_mode: If True, crop only upper 60% of face (mask simulation).
                         If False, use the full face bounding box.

        Returns:
            List of FaceRegion objects, one per detected face.
        """
        if self._backend == "mediapipe":
            return self._detect_mediapipe(image_bgr, masked_mode)
        elif self._backend == "haar":
            return self._detect_haar(image_bgr, masked_mode)
        else:
            logger.warning("No face detection backend available")
            return []

    def _detect_mediapipe(self, image_bgr: np.ndarray, masked_mode: bool) -> list[FaceRegion]:
        """Detect faces using MediaPipe Face Detection."""
        h, w = image_bgr.shape[:2]
        # MediaPipe expects RGB input
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        results = self._mp_detector.process(image_rgb)

        faces: list[FaceRegion] = []
        if not results.detections:
            return faces

        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            confidence = detection.score[0]

            # Convert relative coordinates to absolute pixel values
            fx = max(0, int(bbox.xmin * w))
            fy = max(0, int(bbox.ymin * h))
            fw = min(int(bbox.width * w), w - fx)
            fh = min(int(bbox.height * h), h - fy)

            # Skip tiny detections (noise)
            if fw < w * MIN_FACE_FRACTION or fh < h * MIN_FACE_FRACTION:
                continue

            face = self._extract_regions(image_bgr, fx, fy, fw, fh, confidence, masked_mode)
            if face is not None:
                faces.append(face)

        return faces

    def _detect_haar(self, image_bgr: np.ndarray, masked_mode: bool) -> list[FaceRegion]:
        """Detect faces using Haar Cascade classifier."""
        h, w = image_bgr.shape[:2]
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

        # Detect faces — parameters tuned for webcam-distance faces
        detections = self._haar_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(int(w * MIN_FACE_FRACTION), int(h * MIN_FACE_FRACTION)),
        )

        faces: list[FaceRegion] = []
        for (fx, fy, fw, fh) in detections:
            face = self._extract_regions(image_bgr, fx, fy, fw, fh, 0.9, masked_mode)
            if face is not None:
                faces.append(face)

        return faces

    @staticmethod
    def _extract_regions(
        image_bgr: np.ndarray,
        fx: int, fy: int, fw: int, fh: int,
        confidence: float,
        masked_mode: bool,
    ) -> FaceRegion | None:
        """
        Extract the full face and upper-face regions from the image.

        The upper face region is the top UPPER_FACE_RATIO (60%) of the face bbox,
        which contains forehead, eyebrows, and eyes — the regions visible above a mask.
        """
        h, w = image_bgr.shape[:2]

        # Clamp coordinates to image bounds
        x1 = max(0, fx)
        y1 = max(0, fy)
        x2 = min(w, fx + fw)
        y2 = min(h, fy + fh)

        if x2 <= x1 or y2 <= y1:
            return None

        # Extract full face
        full_face = image_bgr[y1:y2, x1:x2].copy()

        # Extract upper face (top 60%)
        upper_h = int((y2 - y1) * UPPER_FACE_RATIO)
        upper_y2 = y1 + upper_h
        upper_face = image_bgr[y1:upper_y2, x1:x2].copy()

        if upper_face.size == 0 or full_face.size == 0:
            return None

        return FaceRegion(
            x=x1, y=y1, w=x2 - x1, h=y2 - y1,
            upper_face=upper_face,
            full_face=full_face,
            confidence=confidence,
        )

    def draw_annotations(
        self,
        image_bgr: np.ndarray,
        face: FaceRegion,
        emotion: str,
        confidence: float,
        masked_mode: bool = True,
    ) -> np.ndarray:
        """
        Draw bounding boxes and emotion labels on the image.

        In masked mode, a dashed line shows the upper/lower face split,
        and only the upper region is highlighted as the analysis area.
        """
        annotated = image_bgr.copy()
        x, y, w, h = face.x, face.y, face.w, face.h

        # Color based on emotion
        EMOTION_COLORS = {
            "happy": (0, 200, 0),       # green
            "sad": (200, 100, 0),        # dark blue
            "angry": (0, 0, 220),        # red
            "surprise": (0, 220, 220),   # yellow
            "fear": (180, 0, 180),       # purple
            "disgust": (0, 140, 140),    # olive
            "neutral": (180, 180, 180),  # gray
        }
        color = EMOTION_COLORS.get(emotion, (0, 255, 0))

        if masked_mode:
            # Draw upper face region (analysis area)
            upper_h = int(h * UPPER_FACE_RATIO)
            cv2.rectangle(annotated, (x, y), (x + w, y + upper_h), color, 2)

            # Draw mask area (lower face) with translucent overlay
            overlay = annotated.copy()
            cv2.rectangle(overlay, (x, y + upper_h), (x + w, y + h), (100, 100, 100), -1)
            cv2.addWeighted(overlay, 0.3, annotated, 0.7, 0, annotated)

            # Dashed line at the mask boundary
            dash_y = y + upper_h
            for dx in range(x, x + w, 8):
                cv2.line(annotated, (dx, dash_y), (min(dx + 4, x + w), dash_y), (255, 255, 255), 1)

            # Label "MASK AREA" on the lower part
            cv2.putText(
                annotated, "MASK", (x + 4, y + upper_h + 16),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1,
            )
        else:
            # Full face bounding box
            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)

        # Emotion label with background
        label = f"{emotion.upper()} {confidence:.0%}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        (tw, th), _ = cv2.getTextSize(label, font, font_scale, thickness)
        cv2.rectangle(annotated, (x, y - th - 10), (x + tw + 8, y), color, -1)
        cv2.putText(annotated, label, (x + 4, y - 5), font, font_scale, (255, 255, 255), thickness)

        return annotated

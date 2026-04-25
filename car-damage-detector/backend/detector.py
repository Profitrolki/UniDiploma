"""YOLOv8-based car damage detection with mock fallback."""

from __future__ import annotations

import logging
import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from schemas import (
    DAMAGE_CLASSES,
    BoundingBox,
    DamageType,
    Detection,
    Severity,
)

logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).parent / "models" / "damage_model.pt"


class DamageDetector:
    """Detects car damage using YOLOv8 or falls back to mock results."""

    def __init__(self) -> None:
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        """Attempt to load the YOLOv8 model, fall back to mock mode."""
        if MODEL_PATH.exists():
            try:
                from ultralytics import YOLO
                self.model = YOLO(str(MODEL_PATH))
                logger.info("YOLOv8 damage model loaded from %s", MODEL_PATH)
                return
            except Exception as e:
                logger.warning("Failed to load YOLOv8 model: %s", e)

        logger.warning(
            "Model not found at %s — running in MOCK detection mode. "
            "See README for instructions on adding a trained model.",
            MODEL_PATH,
        )

    @property
    def is_mock(self) -> bool:
        return self.model is None

    def detect(
        self, image_path: str, conf_threshold: float = 0.25
    ) -> tuple[np.ndarray, list[Detection]]:
        """
        Run detection on an image.

        Returns:
            (annotated_image_bgr, list_of_detections)
        """
        img_bgr = cv2.imread(image_path)
        if img_bgr is None:
            raise ValueError(f"Could not read image: {image_path}")

        h, w = img_bgr.shape[:2]
        image_area = h * w

        if self.model is not None:
            return self._detect_real(img_bgr, image_area, conf_threshold)
        return self._detect_mock(img_bgr, image_area)

    def _detect_real(
        self, img_bgr: np.ndarray, image_area: int, conf_threshold: float
    ) -> tuple[np.ndarray, list[Detection]]:
        """Run actual YOLOv8 inference."""
        results = self.model(img_bgr, conf=conf_threshold, verbose=False)
        detections: list[Detection] = []
        annotated = img_bgr.copy()

        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for box in boxes:
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                x1, y1, x2, y2 = box.xyxy[0].tolist()

                cls_info = DAMAGE_CLASSES.get(cls_id)
                if cls_info is None:
                    continue

                box_area = (x2 - x1) * (y2 - y1)
                area_pct = (box_area / image_area) * 100
                severity = self._area_to_severity(area_pct)

                detection = Detection(
                    damage_type=cls_info["name"],
                    label=cls_info["label"],
                    confidence=round(conf, 3),
                    severity=severity,
                    bbox=BoundingBox(x1=x1, y1=y1, x2=x2, y2=y2),
                    area_percent=round(area_pct, 2),
                )
                detections.append(detection)
                self._draw_box(annotated, detection, cls_info["color"])

        return annotated, detections

    def _detect_mock(
        self, img_bgr: np.ndarray, image_area: int
    ) -> tuple[np.ndarray, list[Detection]]:
        """Generate synthetic detections for demo/testing.

        Uses Canny edge detection and contour analysis to find regions
        with high visual complexity (edges/texture), which often
        correlate with damaged areas on a car.  Bounding boxes are
        placed around the most edge-dense regions rather than at
        random positions.
        """
        h, w = img_bgr.shape[:2]
        annotated = img_bgr.copy()
        detections: list[Detection] = []

        # --- Find visually complex regions via edge detection ----------
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)

        # Dilate edges so nearby edges merge into blobs
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
        dilated = cv2.dilate(edges, kernel, iterations=2)

        contours, _ = cv2.findContours(
            dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        # Score each contour by its edge density (edge pixels / area)
        scored_regions: list[tuple[float, tuple[int, int, int, int]]] = []
        min_box = int(min(w, h) * 0.06)  # ignore tiny contours
        for cnt in contours:
            x, y, cw, ch = cv2.boundingRect(cnt)
            if cw < min_box or ch < min_box:
                continue
            roi_edges = edges[y : y + ch, x : x + cw]
            edge_density = float(np.count_nonzero(roi_edges)) / max(cw * ch, 1)
            scored_regions.append((edge_density, (x, y, x + cw, y + ch)))

        # Sort by edge density descending (most complex first)
        scored_regions.sort(key=lambda r: r[0], reverse=True)

        # --- Pick top regions and assign damage classes ----------------
        num_damages = random.randint(2, 5)
        used_classes = random.sample(
            list(DAMAGE_CLASSES.keys()), min(num_damages, len(DAMAGE_CLASSES))
        )

        for idx, cls_id in enumerate(used_classes):
            cls_info = DAMAGE_CLASSES[cls_id]

            if idx < len(scored_regions):
                # Use a high-edge-density region with slight random jitter
                _, (rx1, ry1, rx2, ry2) = scored_regions[idx]
                # Add a small random expansion/shift so boxes aren't pixel-perfect
                jw = int((rx2 - rx1) * random.uniform(-0.1, 0.15))
                jh = int((ry2 - ry1) * random.uniform(-0.1, 0.15))
                x1 = max(0, rx1 - jw)
                y1 = max(0, ry1 - jh)
                x2 = min(w, rx2 + jw)
                y2 = min(h, ry2 + jh)
            else:
                # Fallback: random box (rarely needed)
                bw = random.randint(int(w * 0.08), int(w * 0.30))
                bh = random.randint(int(h * 0.08), int(h * 0.30))
                x1 = random.randint(0, max(0, w - bw))
                y1 = random.randint(0, max(0, h - bh))
                x2 = min(x1 + bw, w)
                y2 = min(y1 + bh, h)

            box_area = (x2 - x1) * (y2 - y1)
            area_pct = (box_area / image_area) * 100
            severity = self._area_to_severity(area_pct)
            conf = round(random.uniform(0.55, 0.97), 3)

            detection = Detection(
                damage_type=cls_info["name"],
                label=cls_info["label"],
                confidence=conf,
                severity=severity,
                bbox=BoundingBox(
                    x1=float(x1), y1=float(y1), x2=float(x2), y2=float(y2)
                ),
                area_percent=round(area_pct, 2),
            )
            detections.append(detection)
            self._draw_box(annotated, detection, cls_info["color"])

        return annotated, detections

    @staticmethod
    def _area_to_severity(area_pct: float) -> Severity:
        if area_pct < 2.0:
            return Severity.LOW
        elif area_pct < 6.0:
            return Severity.MEDIUM
        return Severity.HIGH

    @staticmethod
    def _draw_box(
        img: np.ndarray,
        detection: Detection,
        color: tuple[int, int, int],
    ) -> None:
        """Draw a labeled bounding box on the image."""
        b = detection.bbox
        x1, y1, x2, y2 = int(b.x1), int(b.y1), int(b.x2), int(b.y2)

        # Draw filled rectangle background for label
        label_text = f"{detection.damage_type.value} {detection.confidence:.0%}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2

        # Box
        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

        # Severity indicator — thicker border for higher severity
        if detection.severity == Severity.HIGH:
            cv2.rectangle(img, (x1 - 1, y1 - 1), (x2 + 1, y2 + 1), (0, 0, 255), 3)

        # Label background
        (tw, th), _ = cv2.getTextSize(label_text, font, font_scale, thickness)
        cv2.rectangle(img, (x1, y1 - th - 10), (x1 + tw + 8, y1), color, -1)

        # Label text (black on colored bg)
        cv2.putText(img, label_text, (x1 + 4, y1 - 5), font, font_scale, (0, 0, 0), thickness)

        # Severity badge
        sev_text = detection.severity.value.upper()
        sev_color = {Severity.LOW: (0, 200, 200), Severity.MEDIUM: (0, 165, 255), Severity.HIGH: (0, 0, 255)}
        cv2.putText(img, sev_text, (x1 + 4, y2 - 5), font, 0.5, sev_color[detection.severity], 2)


def download_model() -> None:
    """Download/initialize the YOLOv8 base model for fine-tuning."""
    try:
        from ultralytics import YOLO
    except ImportError:
        print("Install ultralytics: pip install ultralytics")
        return

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.exists():
        print(f"Model already exists at {MODEL_PATH}")
        return

    print("Downloading YOLOv8n base model...")
    model = YOLO("yolov8n.pt")
    print(
        f"Base model downloaded. To fine-tune on car damage data, run:\n"
        f"  yolo detect train model=yolov8n.pt data=damage_dataset.yaml epochs=100\n"
        f"Then copy best.pt to {MODEL_PATH}"
    )


if __name__ == "__main__":
    download_model()

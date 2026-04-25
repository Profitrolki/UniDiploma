"""
FastAPI backend for real-time masked emotion detection.

Provides:
- WebSocket endpoint for real-time webcam stream processing
- REST endpoint for single image emotion analysis
- Health check with model/backend status

The system detects faces in video frames, optionally crops to the upper
face region (simulating mask-wearing), and classifies the emotion.
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import time
import uuid
from pathlib import Path

import cv2
import numpy as np
from fastapi import FastAPI, File, Query, UploadFile, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from emotion_detector import EmotionDetector, EMOTIONS, EMOTION_EMOJIS
from face_processor import FaceProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

app = FastAPI(
    title="Masked Emotion Detection API",
    description="Real-time emotion recognition through face masks using upper-face analysis",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# Initialize processing pipeline
face_processor = FaceProcessor()
emotion_detector = EmotionDetector()


# ── Health Check ──

@app.get("/api/health")
def health():
    """Report system status including which ML backends are active."""
    return {
        "status": "ok",
        "face_backend": face_processor.backend_name,
        "emotion_backend": emotion_detector.backend_name,
        "is_mock": emotion_detector.is_mock,
        "emotions": EMOTIONS,
    }


# ── REST: Single Image Analysis ──

@app.post("/api/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    masked_mode: bool = Query(default=True, description="Use upper-face only (mask mode)"),
):
    """
    Upload a single image for emotion analysis.

    Returns detected faces with their emotion classifications,
    plus an annotated image with bounding boxes and labels.
    """
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported type: {file.content_type}")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large (max 10 MB)")

    # Decode image
    np_arr = np.frombuffer(contents, np.uint8)
    image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise HTTPException(400, "Invalid image data")

    # Process the image
    result = _process_frame(image_bgr, masked_mode)

    # Save annotated image
    image_id = str(uuid.uuid4())
    annotated_path = UPLOAD_DIR / f"{image_id}_annotated.jpg"
    cv2.imwrite(str(annotated_path), result["annotated_image"])

    # Encode annotated image as base64 for inline display
    _, buffer = cv2.imencode(".jpg", result["annotated_image"], [cv2.IMWRITE_JPEG_QUALITY, 85])
    annotated_b64 = base64.b64encode(buffer).decode("utf-8")

    return {
        "image_id": image_id,
        "annotated_image_url": f"/uploads/{image_id}_annotated.jpg",
        "annotated_image_b64": annotated_b64,
        "faces": result["faces"],
        "face_count": len(result["faces"]),
        "masked_mode": masked_mode,
        "processing_time_ms": result["processing_time_ms"],
    }


# ── WebSocket: Real-time Stream ──

@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """
    Real-time emotion detection over WebSocket.

    Protocol:
    - Client sends JSON: {"frame": "<base64 JPEG>", "masked_mode": true/false}
    - Server responds JSON: {
        "faces": [...],
        "annotated_frame": "<base64 JPEG>",
        "timestamp": float,
        "fps": float
      }
    """
    await websocket.accept()
    logger.info("WebSocket client connected")

    frame_count = 0
    start_time = time.time()

    try:
        while True:
            # Receive frame from client
            data = await websocket.receive_text()
            message = json.loads(data)

            frame_b64 = message.get("frame", "")
            masked_mode = message.get("masked_mode", True)

            # Decode the base64 JPEG frame
            try:
                frame_bytes = base64.b64decode(frame_b64)
                np_arr = np.frombuffer(frame_bytes, np.uint8)
                frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            except Exception:
                await websocket.send_json({"error": "Invalid frame data"})
                continue

            if frame_bgr is None:
                await websocket.send_json({"error": "Could not decode frame"})
                continue

            # Process the frame
            result = _process_frame(frame_bgr, masked_mode)

            # Encode annotated frame back to base64 JPEG
            _, buffer = cv2.imencode(
                ".jpg", result["annotated_image"],
                [cv2.IMWRITE_JPEG_QUALITY, 75],  # Lower quality for speed
            )
            annotated_b64 = base64.b64encode(buffer).decode("utf-8")

            # Calculate FPS
            frame_count += 1
            elapsed = time.time() - start_time
            fps = frame_count / elapsed if elapsed > 0 else 0

            # Send result back
            await websocket.send_json({
                "faces": result["faces"],
                "annotated_frame": annotated_b64,
                "face_count": len(result["faces"]),
                "masked_mode": masked_mode,
                "timestamp": time.time(),
                "fps": round(fps, 1),
                "processing_time_ms": result["processing_time_ms"],
            })

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error("WebSocket error: %s", e)
        try:
            await websocket.close()
        except Exception:
            pass


# ── Core Processing Logic ──

def _process_frame(image_bgr: np.ndarray, masked_mode: bool) -> dict:
    """
    Process a single frame: detect faces, classify emotions, annotate.

    Args:
        image_bgr: Input image in BGR format.
        masked_mode: If True, analyze only the upper 60% of the face.

    Returns:
        {
            "faces": [{"emotion": str, "confidence": float, ...}, ...],
            "annotated_image": np.ndarray (BGR),
            "processing_time_ms": float
        }
    """
    t0 = time.time()

    # Step 1: Detect faces and extract regions
    face_regions = face_processor.detect_faces(image_bgr, masked_mode)

    faces_data = []
    annotated = image_bgr.copy()

    for face in face_regions:
        # Step 2: Choose which region to classify
        # In masked mode, we use only the upper face (above the mask line)
        # In full mode, we use the entire face
        analysis_region = face.upper_face if masked_mode else face.full_face

        # Step 3: Classify emotion
        emotion_result = emotion_detector.predict(analysis_region)

        # Step 4: Draw annotations on the image
        annotated = face_processor.draw_annotations(
            annotated,
            face,
            emotion_result["dominant_emotion"],
            emotion_result["confidence"],
            masked_mode,
        )

        # Step 5: Compile face data for the response
        faces_data.append({
            "bbox": {"x": int(face.x), "y": int(face.y), "w": int(face.w), "h": int(face.h)},
            "detection_confidence": round(float(face.confidence), 4),
            **{k: (float(v) if isinstance(v, (np.floating, np.integer)) else
                   {kk: float(vv) for kk, vv in v.items()} if isinstance(v, dict) else v)
               for k, v in emotion_result.items()},
        })

    processing_time = (time.time() - t0) * 1000  # ms

    return {
        "faces": faces_data,
        "annotated_image": annotated,
        "processing_time_ms": round(processing_time, 1),
    }

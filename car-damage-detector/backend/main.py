"""FastAPI backend for car damage detection."""

from __future__ import annotations

import logging
import shutil
import uuid
from pathlib import Path

import cv2
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from detector import DamageDetector
from report_generator import generate_report
from schemas import Claim, ClaimImage, DetectionResponse, ReportRequest

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
REPORTS_DIR = Path(__file__).parent / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

app = FastAPI(
    title="Car Damage Detection API",
    description="AI-powered vehicle damage detection for insurance claims",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded/annotated images
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
app.mount("/reports", StaticFiles(directory=str(REPORTS_DIR)), name="reports")

# In-memory claim store (replace with DB in production)
claims_store: dict[str, Claim] = {}

# Initialize detector
detector = DamageDetector()


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "model_loaded": not detector.is_mock,
        "mode": "mock" if detector.is_mock else "yolov8",
    }


@app.post("/api/detect", response_model=DetectionResponse)
async def detect_damage(
    file: UploadFile = File(...),
    claim_id: str | None = None,
):
    """Upload an image and detect car damages."""
    # Validate file type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.content_type}. Allowed: {', '.join(ALLOWED_TYPES)}",
        )

    # Read and validate file size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 10 MB.")

    # Generate IDs
    cid = uuid.UUID(claim_id) if claim_id else uuid.uuid4()
    image_id = str(uuid.uuid4())

    # Determine extension from content type
    ext_map = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    ext = ext_map.get(file.content_type, ".jpg")

    # Save original
    original_filename = f"{image_id}_original{ext}"
    original_path = UPLOAD_DIR / original_filename
    original_path.write_bytes(contents)

    # Run detection
    try:
        annotated_bgr, detections = detector.detect(str(original_path))
    except Exception as e:
        logger.error("Detection failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Detection failed: {e}")

    # Save annotated image
    annotated_filename = f"{image_id}_annotated.jpg"
    annotated_path = UPLOAD_DIR / annotated_filename
    cv2.imwrite(str(annotated_path), annotated_bgr, [cv2.IMWRITE_JPEG_QUALITY, 90])

    # Get image dimensions
    h, w = annotated_bgr.shape[:2]

    response = DetectionResponse(
        claim_id=cid,
        image_id=image_id,
        original_image_url=f"/uploads/{original_filename}",
        annotated_image_url=f"/uploads/{annotated_filename}",
        detections=detections,
        image_width=w,
        image_height=h,
    )

    # Update claim store
    cid_str = str(cid)
    if cid_str not in claims_store:
        claims_store[cid_str] = Claim(claim_id=cid)

    claim = claims_store[cid_str]
    if len(claim.images) >= 5:
        raise HTTPException(status_code=400, detail="Maximum 5 images per claim.")

    claim.images.append(
        ClaimImage(
            image_id=image_id,
            original_image_url=f"/uploads/{original_filename}",
            annotated_image_url=f"/uploads/{annotated_filename}",
            detections=detections,
        )
    )
    claim.total_damages = sum(len(img.detections) for img in claim.images)

    return response


@app.post("/api/report")
async def create_report(request: ReportRequest):
    """Generate a PDF report for a claim."""
    # Resolve image URLs to local file paths
    resolved_images: list[ClaimImage] = []
    for img in request.images:
        resolved_images.append(
            ClaimImage(
                image_id=img.image_id,
                original_image_url=str(UPLOAD_DIR / Path(img.original_image_url).name),
                annotated_image_url=str(UPLOAD_DIR / Path(img.annotated_image_url).name),
                detections=img.detections,
            )
        )

    try:
        report_path = generate_report(
            claim_id=request.claim_id,
            images=resolved_images,
            vehicle_info=request.vehicle_info,
        )
    except Exception as e:
        logger.error("Report generation failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Report generation failed: {e}")

    filename = Path(report_path).name
    return {"report_url": f"/reports/{filename}", "filename": filename}


@app.get("/api/report/{filename}")
async def download_report(filename: str):
    """Download a generated PDF report."""
    filepath = REPORTS_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Report not found.")
    return FileResponse(str(filepath), media_type="application/pdf", filename=filename)


@app.get("/api/claim/{claim_id}")
async def get_claim(claim_id: str):
    """Retrieve a saved claim by ID."""
    claim = claims_store.get(claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Claim not found.")
    return claim

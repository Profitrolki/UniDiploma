"""Pydantic models for request/response schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class DamageType(str, Enum):
    SCRATCH = "scratch"
    DENT = "dent"
    BROKEN_GLASS = "broken_glass"
    BROKEN_LAMP = "broken_lamp"
    FLAT_TIRE = "flat_tire"
    BUMPER_DAMAGE = "bumper_damage"
    BODY_PANEL_DAMAGE = "body_panel_damage"


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Maps damage type index to class info
DAMAGE_CLASSES = {
    0: {"name": DamageType.SCRATCH, "label": "Царапина / Scratch", "color": (255, 230, 0)},
    1: {"name": DamageType.DENT, "label": "Вмятина / Dent", "color": (255, 165, 0)},
    2: {"name": DamageType.BROKEN_GLASS, "label": "Разбитое стекло / Broken Glass", "color": (255, 0, 0)},
    3: {"name": DamageType.BROKEN_LAMP, "label": "Разбитая фара / Broken Lamp", "color": (200, 0, 0)},
    4: {"name": DamageType.FLAT_TIRE, "label": "Спущенная шина / Flat Tire", "color": (128, 0, 128)},
    5: {"name": DamageType.BUMPER_DAMAGE, "label": "Повреждение бампера / Bumper Damage", "color": (0, 0, 255)},
    6: {"name": DamageType.BODY_PANEL_DAMAGE, "label": "Повреждение кузова / Body Panel Damage", "color": (0, 128, 255)},
}


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class Detection(BaseModel):
    damage_type: DamageType
    label: str
    confidence: float = Field(ge=0.0, le=1.0)
    severity: Severity
    bbox: BoundingBox
    area_percent: float = Field(ge=0.0, le=100.0, description="Percent of image area covered")


class DetectionResponse(BaseModel):
    claim_id: UUID = Field(default_factory=uuid4)
    image_id: str
    original_image_url: str
    annotated_image_url: str
    detections: list[Detection]
    image_width: int
    image_height: int
    processed_at: datetime = Field(default_factory=datetime.utcnow)


class ClaimImage(BaseModel):
    image_id: str
    original_image_url: str
    annotated_image_url: str
    detections: list[Detection]


class Claim(BaseModel):
    claim_id: UUID = Field(default_factory=uuid4)
    images: list[ClaimImage] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    total_damages: int = 0
    summary: Optional[str] = None


class ReportRequest(BaseModel):
    claim_id: UUID
    images: list[ClaimImage]
    vehicle_info: Optional[str] = None

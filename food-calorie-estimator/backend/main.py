"""FastAPI backend for food recognition and calorie estimation."""

from __future__ import annotations

import csv
import io
import logging
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from classifier import FoodClassifier
from nutrition_db import calculate_nutrition, get_all_foods, get_food, search_foods
import diary

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

app = FastAPI(
    title="Food Calorie Estimator API",
    description="AI-powered food recognition with nutritional analysis and daily food diary",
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

# Initialize classifier
classifier = FoodClassifier()


# ── Pydantic schemas ──

class DiaryAddRequest(BaseModel):
    food_id: str
    portion_multiplier: float = Field(default=1.0, ge=0.25, le=5.0)
    meal_type: str = Field(default="snack", pattern="^(breakfast|lunch|dinner|snack)$")


class WaterAddRequest(BaseModel):
    amount_ml: int = Field(ge=50, le=2000)


class BMIRequest(BaseModel):
    weight_kg: float = Field(ge=20, le=300)
    height_cm: float = Field(ge=100, le=250)
    age: int = Field(ge=10, le=120)
    gender: str = Field(pattern="^(male|female)$")
    activity_level: str = Field(
        default="moderate",
        pattern="^(sedentary|light|moderate|active|very_active)$",
    )


# ── Endpoints ──

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "model_loaded": not classifier.is_mock,
        "mode": "mock" if classifier.is_mock else "efficientnet",
        "food_count": len(get_all_foods()),
    }


@app.post("/api/recognize")
async def recognize_food(
    file: UploadFile = File(...),
    top_k: int = Query(default=3, ge=1, le=10),
):
    """Upload a food image and get top-k predictions with nutrition data."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported type: {file.content_type}")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large (max 10 MB)")

    # Save image
    ext_map = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    ext = ext_map.get(file.content_type, ".jpg")
    image_id = str(uuid.uuid4())
    image_path = UPLOAD_DIR / f"{image_id}{ext}"
    image_path.write_bytes(contents)

    # Classify
    try:
        predictions = classifier.predict(str(image_path), top_k=top_k)
    except Exception as e:
        logger.error("Classification failed: %s", e)
        raise HTTPException(500, f"Classification error: {e}")

    # Enrich with nutrition data
    results = []
    for pred in predictions:
        nutrition = calculate_nutrition(pred["food_id"])
        if nutrition:
            results.append({
                **pred,
                "nutrition": nutrition,
            })

    return {
        "image_url": f"/uploads/{image_id}{ext}",
        "predictions": results,
        "is_mock": classifier.is_mock,
    }


@app.get("/api/food/{food_id}")
def get_food_info(food_id: str, portion_multiplier: float = Query(default=1.0, ge=0.25, le=5.0)):
    """Get nutrition info for a specific food, scaled by portion multiplier."""
    result = calculate_nutrition(food_id, portion_multiplier)
    if result is None:
        raise HTTPException(404, f"Food not found: {food_id}")
    return result


@app.get("/api/foods")
def list_foods():
    """List all available foods."""
    db = get_all_foods()
    return [{"food_id": fid, **info} for fid, info in db.items()]


@app.get("/api/foods/search")
def search(q: str = Query(min_length=1)):
    """Search foods by name."""
    return search_foods(q)


# ── Diary endpoints ──

@app.post("/api/diary")
def add_diary_entry(req: DiaryAddRequest):
    """Add a food entry to today's diary."""
    nutrition = calculate_nutrition(req.food_id, req.portion_multiplier)
    if nutrition is None:
        raise HTTPException(404, f"Food not found: {req.food_id}")

    entry = diary.add_entry(
        food_id=req.food_id,
        food_name=nutrition["name_en"],
        portion_g=nutrition["portion_g"],
        portion_multiplier=req.portion_multiplier,
        calories=nutrition["per_portion"]["calories"],
        protein=nutrition["per_portion"]["protein"],
        fat=nutrition["per_portion"]["fat"],
        carbs=nutrition["per_portion"]["carbs"],
        fiber=nutrition["per_portion"]["fiber"],
        meal_type=req.meal_type,
    )
    return entry


@app.get("/api/diary/today")
def get_today():
    """Get today's diary entries and totals."""
    return diary.get_today_summary()


@app.get("/api/diary/week")
def get_week():
    """Get 7-day summary for weekly chart."""
    return diary.get_week_summary()


@app.delete("/api/diary/{entry_id}")
def delete_diary_entry(entry_id: str):
    """Remove a diary entry."""
    if not diary.delete_entry(entry_id):
        raise HTTPException(404, "Entry not found")
    return {"status": "deleted"}


# ── Water tracker ──

@app.post("/api/water")
def add_water(req: WaterAddRequest):
    """Log water intake."""
    return diary.add_water(req.amount_ml)


@app.get("/api/water/today")
def get_water():
    """Get today's water intake total."""
    return diary.get_today_water()


# ── BMI calculator ──

@app.post("/api/bmi")
def calculate_bmi(req: BMIRequest):
    """Calculate BMI and recommended daily calorie intake."""
    height_m = req.height_cm / 100
    bmi = round(req.weight_kg / (height_m ** 2), 1)

    # BMI classification
    if bmi < 18.5:
        category = "underweight"
    elif bmi < 25:
        category = "normal"
    elif bmi < 30:
        category = "overweight"
    else:
        category = "obese"

    # Basal Metabolic Rate (Mifflin-St Jeor)
    if req.gender == "male":
        bmr = 10 * req.weight_kg + 6.25 * req.height_cm - 5 * req.age + 5
    else:
        bmr = 10 * req.weight_kg + 6.25 * req.height_cm - 5 * req.age - 161

    # Activity multiplier
    multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
    }
    tdee = round(bmr * multipliers[req.activity_level])

    return {
        "bmi": bmi,
        "category": category,
        "bmr": round(bmr),
        "tdee": tdee,
        "recommended_calories": tdee,
        "macros_suggestion": {
            "protein_g": round(tdee * 0.25 / 4),
            "fat_g": round(tdee * 0.30 / 9),
            "carbs_g": round(tdee * 0.45 / 4),
        },
    }


# ── CSV export ──

@app.get("/api/diary/export")
def export_diary_csv():
    """Export today's diary as CSV."""
    data = diary.get_today_summary()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Food", "Portion (g)", "Calories", "Protein (g)", "Fat (g)", "Carbs (g)", "Fiber (g)", "Meal"])
    for e in data["entries"]:
        writer.writerow([
            e["food_name"], e["portion_g"], e["calories"],
            e["protein"], e["fat"], e["carbs"], e["fiber"], e["meal_type"],
        ])
    writer.writerow([])
    writer.writerow(["TOTALS", "", data["totals"]["calories"], data["totals"]["protein"],
                      data["totals"]["fat"], data["totals"]["carbs"], data["totals"]["fiber"], ""])
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=food_diary_{data['date']}.csv"},
    )

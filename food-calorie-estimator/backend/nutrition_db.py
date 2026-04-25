"""Nutritional data lookup and calculation service."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

NUTRITION_PATH = Path(__file__).parent / "data" / "nutrition.json"

with open(NUTRITION_PATH, "r", encoding="utf-8") as f:
    _DB: dict = json.load(f)


def get_all_foods() -> dict:
    """Return the full nutrition database."""
    return _DB


def get_food(food_id: str) -> Optional[dict]:
    """Look up nutrition info for a food by ID."""
    return _DB.get(food_id)


def search_foods(query: str) -> list[dict]:
    """Search foods by name (English or Uzbek/Russian)."""
    query_lower = query.lower().strip()
    results = []
    for fid, info in _DB.items():
        searchable = f"{fid} {info['name_en']} {info['name_uz']}".lower()
        if query_lower in searchable:
            results.append({"food_id": fid, **info})
    return results


def calculate_nutrition(food_id: str, portion_multiplier: float = 1.0) -> Optional[dict]:
    """
    Calculate nutritional values for a food item scaled by portion multiplier.

    The nutrition.json values are per 100g. We compute:
      - per_100g: raw values from DB
      - per_portion: values scaled to (portion_g * multiplier)
    """
    food = _DB.get(food_id)
    if food is None:
        return None

    portion_g = food["portion_g"] * portion_multiplier

    # Values in DB are per 100g
    scale = portion_g / 100.0

    return {
        "food_id": food_id,
        "name_en": food["name_en"],
        "name_uz": food["name_uz"],
        "category": food["category"],
        "description": food["description"],
        "portion_g": round(portion_g),
        "portion_multiplier": portion_multiplier,
        "per_100g": {
            "calories": food["calories"],
            "protein": food["protein"],
            "fat": food["fat"],
            "carbs": food["carbs"],
            "fiber": food["fiber"],
        },
        "per_portion": {
            "calories": round(food["calories"] * scale, 1),
            "protein": round(food["protein"] * scale, 1),
            "fat": round(food["fat"] * scale, 1),
            "carbs": round(food["carbs"] * scale, 1),
            "fiber": round(food["fiber"] * scale, 1),
        },
    }

"""Food diary — SQLite storage with SQLAlchemy."""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from typing import Optional

from sqlalchemy import Column, Date, DateTime, Float, Integer, String, create_engine, func
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DB_PATH = "sqlite:///food_diary.db"

engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class DiaryEntry(Base):
    __tablename__ = "diary_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    food_id = Column(String, nullable=False)
    food_name = Column(String, nullable=False)
    portion_g = Column(Float, nullable=False)
    portion_multiplier = Column(Float, default=1.0)
    calories = Column(Float, nullable=False)
    protein = Column(Float, nullable=False)
    fat = Column(Float, nullable=False)
    carbs = Column(Float, nullable=False)
    fiber = Column(Float, default=0.0)
    meal_type = Column(String, default="snack")  # breakfast, lunch, dinner, snack
    entry_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)


class WaterEntry(Base):
    __tablename__ = "water_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    amount_ml = Column(Integer, nullable=False)
    entry_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create tables
Base.metadata.create_all(bind=engine)


def get_db() -> Session:
    db = SessionLocal()
    try:
        return db
    except Exception:
        db.close()
        raise


def add_entry(
    food_id: str,
    food_name: str,
    portion_g: float,
    portion_multiplier: float,
    calories: float,
    protein: float,
    fat: float,
    carbs: float,
    fiber: float,
    meal_type: str = "snack",
) -> dict:
    """Add a food entry to today's diary."""
    db = get_db()
    try:
        entry = DiaryEntry(
            food_id=food_id,
            food_name=food_name,
            portion_g=portion_g,
            portion_multiplier=portion_multiplier,
            calories=calories,
            protein=protein,
            fat=fat,
            carbs=carbs,
            fiber=fiber,
            meal_type=meal_type,
            entry_date=date.today(),
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return _entry_to_dict(entry)
    finally:
        db.close()


def get_today_entries() -> list[dict]:
    """Get all diary entries for today."""
    db = get_db()
    try:
        entries = (
            db.query(DiaryEntry)
            .filter(DiaryEntry.entry_date == date.today())
            .order_by(DiaryEntry.created_at)
            .all()
        )
        return [_entry_to_dict(e) for e in entries]
    finally:
        db.close()


def get_today_summary() -> dict:
    """Get today's nutritional totals."""
    entries = get_today_entries()
    totals = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0, "fiber": 0}
    for e in entries:
        for key in totals:
            totals[key] += e[key]
    # Round all values
    totals = {k: round(v, 1) for k, v in totals.items()}
    return {"date": str(date.today()), "entries": entries, "totals": totals, "entry_count": len(entries)}


def get_week_summary() -> list[dict]:
    """Get daily summaries for the last 7 days."""
    db = get_db()
    try:
        today = date.today()
        week_ago = today - timedelta(days=6)

        results = (
            db.query(
                DiaryEntry.entry_date,
                func.sum(DiaryEntry.calories).label("calories"),
                func.sum(DiaryEntry.protein).label("protein"),
                func.sum(DiaryEntry.fat).label("fat"),
                func.sum(DiaryEntry.carbs).label("carbs"),
                func.sum(DiaryEntry.fiber).label("fiber"),
                func.count(DiaryEntry.id).label("count"),
            )
            .filter(DiaryEntry.entry_date >= week_ago)
            .group_by(DiaryEntry.entry_date)
            .order_by(DiaryEntry.entry_date)
            .all()
        )

        # Build a complete 7-day array (fill missing days with zeros)
        day_map = {}
        for r in results:
            day_map[str(r.entry_date)] = {
                "date": str(r.entry_date),
                "calories": round(r.calories or 0, 1),
                "protein": round(r.protein or 0, 1),
                "fat": round(r.fat or 0, 1),
                "carbs": round(r.carbs or 0, 1),
                "fiber": round(r.fiber or 0, 1),
                "entry_count": r.count,
            }

        week = []
        for i in range(7):
            d = str(week_ago + timedelta(days=i))
            if d in day_map:
                week.append(day_map[d])
            else:
                week.append({
                    "date": d,
                    "calories": 0,
                    "protein": 0,
                    "fat": 0,
                    "carbs": 0,
                    "fiber": 0,
                    "entry_count": 0,
                })
        return week
    finally:
        db.close()


def delete_entry(entry_id: str) -> bool:
    """Delete a diary entry by ID."""
    db = get_db()
    try:
        entry = db.query(DiaryEntry).filter(DiaryEntry.id == entry_id).first()
        if entry is None:
            return False
        db.delete(entry)
        db.commit()
        return True
    finally:
        db.close()


def add_water(amount_ml: int) -> dict:
    """Log water intake."""
    db = get_db()
    try:
        entry = WaterEntry(amount_ml=amount_ml, entry_date=date.today())
        db.add(entry)
        db.commit()
        return {"id": entry.id, "amount_ml": amount_ml, "date": str(date.today())}
    finally:
        db.close()


def get_today_water() -> dict:
    """Get today's total water intake."""
    db = get_db()
    try:
        total = (
            db.query(func.sum(WaterEntry.amount_ml))
            .filter(WaterEntry.entry_date == date.today())
            .scalar()
        ) or 0
        return {"date": str(date.today()), "total_ml": total, "goal_ml": 2000}
    finally:
        db.close()


def _entry_to_dict(entry: DiaryEntry) -> dict:
    return {
        "id": entry.id,
        "food_id": entry.food_id,
        "food_name": entry.food_name,
        "portion_g": entry.portion_g,
        "portion_multiplier": entry.portion_multiplier,
        "calories": entry.calories,
        "protein": entry.protein,
        "fat": entry.fat,
        "carbs": entry.carbs,
        "fiber": entry.fiber,
        "meal_type": entry.meal_type,
        "date": str(entry.entry_date),
        "created_at": entry.created_at.isoformat() if entry.created_at else None,
    }

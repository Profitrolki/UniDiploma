# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository overview

This is a diploma project consisting of **three independent FastAPI + React web applications**, each in its own subdirectory with its own `backend/`, `frontend/`, and `docker-compose.yml`:

- `car-damage-detector/` — YOLOv8-based car damage detection that produces annotated images and ReportLab PDF insurance reports.
- `emotion-mask-detector/` — Real-time emotion recognition via WebSocket. Crops the **upper 60%** of detected faces (forehead/eyes/eyebrows) to recognize emotions even when a medical mask is worn.
- `food-calorie-estimator/` — EfficientNetB0 food classifier with 30 classes (10 Uzbek + 20 international), nutrition lookup, and a SQLite-backed daily diary (calories, water, BMI/TDEE).

The repo root also contains diploma-thesis tooling that operates across all three apps: `gen_*_doc_v2.py` (generates `Глава_3_Реализация.docx` Chapter 3 Word documents using `python-docx`), `take_screenshots.py` / `take_new_screenshots.py` (Playwright scripts that screenshot the running frontends into `screenshots/`), and `test_images/` for shared sample inputs.

## Common commands

All three projects follow the same dev workflow. From inside any project directory (`car-damage-detector/`, `emotion-mask-detector/`, or `food-calorie-estimator/`):

```bash
# Backend — Python 3.10+, FastAPI on port 8000
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend — Node 18+, Vite dev server on port 3000
cd frontend
npm install
npm run dev          # dev server with /api proxy to backend:8000
npm run build        # production build → dist/
npm run preview      # preview built dist/

# Full stack via Docker
docker-compose up --build
```

Each Vite config proxies `/api` (and `/uploads`, plus `/ws` for emotion, `/reports` for car) to `localhost:8000`, so the frontend always calls relative paths and the backend must be running for the UI to function.

There is **no test suite, linter, or formatter configured** in any of the three projects — don't invent commands; if checks are needed, run the app and exercise the endpoints directly.

## Mock-mode pattern (shared across all three backends)

Every detector/classifier checks for a model weight file at startup and **silently falls back to a "mock" mode** if the file is missing, so the apps remain fully functional for demos without trained models. When editing detection logic, preserve this pattern — both real and mock paths must return the same response shape.

| Project | Model file | Mock signal |
|---|---|---|
| car-damage-detector | `backend/models/damage_model.pt` (YOLOv8) | `DamageDetector.is_mock` — uses Canny edge density to place plausible boxes |
| emotion-mask-detector | `backend/models/emotion_model.h5` (Keras) | `EmotionDetector.is_mock` — falls through to `fer` library, then random predictions |
| food-calorie-estimator | `backend/models/food_model.h5` (EfficientNetB0) | `FoodClassifier.is_mock` — uses ImageNet base + `IMAGENET_FOOD_MAP` to map ImageNet labels to the 30-class taxonomy |

`/api/health` on each backend reports the active mode and which backends/libraries loaded.

## Per-project architecture notes

### car-damage-detector
- **Pipeline**: `main.py` → `DamageDetector.detect()` (`detector.py`) → `report_generator.generate_report()` (ReportLab PDF).
- **State**: claims are kept in an **in-memory `claims_store: dict`** (max 5 images per claim). Restarting the backend loses claim state. Saved files (`uploads/`, `reports/`) persist on disk.
- **Damage classes** are defined in `schemas.py` as `DAMAGE_CLASSES` (7 types: scratch, dent, broken_glass, broken_lamp, flat_tire, bumper_damage, body_panel_damage), each with a label, color, and Russian translation. Severity (LOW/MEDIUM/HIGH) is computed from bounding-box area as a percentage of image area in `_area_to_severity` — keep that mapping consistent if you change classes.

### emotion-mask-detector
- **Two entry points share one pipeline**: `_process_frame()` is called by both `POST /api/analyze` (REST, single image) and `WS /ws/stream` (real-time webcam at ~2 FPS). Any change to detection/annotation logic affects both.
- **Face → emotion is two stages**: `FaceProcessor.detect_faces()` returns `FaceRegion` objects with both `full_face` and `upper_face` (top 60%) crops; `_process_frame` picks one based on the `masked_mode` flag, then `EmotionDetector.predict()` classifies it. The "masked-mode" innovation lives in the `UPPER_FACE_RATIO = 0.60` constant in `face_processor.py`.
- **Backend cascade**: face detection tries MediaPipe first, then Haar Cascade (always available via OpenCV). Emotion classification tries the custom Keras `.h5` first, then `fer` library, then mock. `health()` reports which one is live via `face_backend` / `emotion_backend`.

### food-calorie-estimator
- **Three data layers**:
  1. `data/nutrition.json` — single source of truth for the 30 food classes. **`FOOD_CLASSES` is derived from this file's keys at import time**, so adding a food requires editing this JSON and retraining the model (`train.py`) so the output layer order matches.
  2. `nutrition_db.py` — pure-Python lookup/calculation over the JSON.
  3. `diary.py` — SQLAlchemy + SQLite (`food_diary.db` in the backend dir) for diary entries and water log. The DB file is auto-created.
- **BMI endpoint** (`POST /api/bmi`) implements Mifflin-St Jeor BMR + activity-level TDEE inline in `main.py:211` and returns macros split 25/30/45 (protein/fat/carbs).

## Cross-cutting conventions
- All three backends use `CORSMiddleware` with `allow_origins=["*"]`, FastAPI on port 8000, and mount `/uploads` (and `/reports` for car) as static dirs that frontends reference by URL.
- All three frontends are React 18 + Vite + Tailwind, plain JS (no TypeScript), no test runner.
- Generated artifacts (uploaded images, reports, DB files, `dist/`, `node_modules/`, `venv/`, `__pycache__/`) live inside each project; don't commit them.
- The diploma scripts at the repo root hardcode the absolute path `/Users/mirzoxid/PycharmProjects/PythonProjectDiploma` — they're authoring tools, not portable utilities.
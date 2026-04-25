# Car Damage Detection — Insurance Claims System

AI-powered vehicle damage detection system for insurance claims processing. Upload photos of damaged vehicles, get automatic damage detection with annotated images, and generate PDF insurance reports.

## Features

- **Drag & drop image upload** — supports JPG, PNG, WebP (max 10 MB, up to 5 per claim)
- **YOLOv8 damage detection** — detects 7 damage types with bounding boxes and severity classification
- **Annotated images** — color-coded bounding boxes with confidence scores
- **PDF report generation** — structured insurance report with images, damage table, and recommendations
- **Mock mode** — works without a trained model for demo/testing purposes

## Damage Classes

| # | Type | Russian |
|---|------|---------|
| 0 | scratch | Царапина |
| 1 | dent | Вмятина |
| 2 | broken_glass | Разбитое стекло |
| 3 | broken_lamp | Разбитая фара |
| 4 | flat_tire | Спущенная шина |
| 5 | bumper_damage | Повреждение бампера |
| 6 | body_panel_damage | Повреждение кузова |

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 in your browser.

### Docker

```bash
docker-compose up --build
```

## Adding a Custom Trained Model

1. Prepare a YOLO-format dataset with the 7 damage classes listed above
2. Train using ultralytics:
   ```bash
   yolo detect train model=yolov8n.pt data=damage_dataset.yaml epochs=100 imgsz=640
   ```
3. Copy the best weights to `backend/models/damage_model.pt`:
   ```bash
   cp runs/detect/train/weights/best.pt backend/models/damage_model.pt
   ```
4. Restart the backend — it will auto-detect and load the model

## Dataset Format (damage_dataset.yaml)

```yaml
path: /path/to/dataset
train: images/train
val: images/val

names:
  0: scratch
  1: dent
  2: broken_glass
  3: broken_lamp
  4: flat_tire
  5: bumper_damage
  6: body_panel_damage
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check + model status |
| POST | `/api/detect` | Upload image, get detections |
| POST | `/api/report` | Generate PDF report |
| GET | `/api/claim/{id}` | Retrieve saved claim |
| GET | `/api/report/{filename}` | Download PDF report |

## Tech Stack

- **Backend:** Python, FastAPI, YOLOv8 (ultralytics), OpenCV, ReportLab
- **Frontend:** React, Tailwind CSS, Vite
- **Detection:** YOLOv8n (fine-tuned) with mock fallback

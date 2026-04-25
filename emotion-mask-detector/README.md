# Emotion Detection Through Face Masks

Real-time emotion recognition system that works even when the person wears a medical mask, by analyzing only the **upper face region** (eyes, eyebrows, forehead).

## Key Innovation

Traditional emotion recognition relies heavily on the mouth and lower face. This system demonstrates that emotions can be classified from the upper 60% of the face alone — the region visible above a medical mask. This is achieved by:

1. Detecting the face bounding box
2. Cropping only the top 60% (forehead + eyebrows + eyes)
3. Classifying the emotion from this cropped region

## Features

- **Real-time WebSocket streaming** — webcam feed processed at ~2 FPS
- **Single image upload** — REST API for one-shot analysis
- **Masked/Full face toggle** — compare accuracy between modes
- **7 emotion classes**: happy, sad, angry, surprise, fear, disgust, neutral
- **Radar chart** — visualize all emotion probabilities simultaneously
- **Emotion timeline** — area chart showing emotion changes over time
- **Detection history** — last 10 results as emoji strip
- **Dark theme UI** — clean, modern design optimized for demo presentations
- **Mock mode** — fully functional without trained model

## Quick Start

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

### Docker

```bash
docker-compose up --build
```

## Face Detection Backends

The system tries these in order:
1. **MediaPipe** (preferred) — fast, accurate face detection
2. **Haar Cascade** (fallback) — bundled with OpenCV, no extra deps

## Emotion Model Backends

1. **Custom Keras model** — place at `backend/models/emotion_model.h5`
2. **FER library** — `pip install fer` (uses pre-trained CNN)
3. **Mock mode** — generates realistic random predictions for demo

## Training a Custom Model

### Step 1: Prepare masked-face dataset

```bash
# Convert FER-2013 to upper-face-only images
python train.py --preprocess --data_dir ./fer2013 --output_dir ./dataset_masked
```

### Step 2: Train

```bash
python train.py --data_dir ./dataset_masked --epochs 50 --batch_size 64
```

The model is saved to `backend/models/emotion_model.h5` automatically.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System status + backend info |
| POST | `/api/analyze` | Upload image, get emotion analysis |
| WS | `/ws/stream` | Real-time webcam stream processing |

### WebSocket Protocol

**Client sends:**
```json
{"frame": "<base64 JPEG>", "masked_mode": true}
```

**Server responds:**
```json
{
  "faces": [{
    "dominant_emotion": "happy",
    "confidence": 0.87,
    "all_emotions": {"happy": 0.87, "neutral": 0.08, ...},
    "emoji": "😄",
    "bbox": {"x": 100, "y": 50, "w": 200, "h": 250}
  }],
  "annotated_frame": "<base64 JPEG>",
  "fps": 2.1,
  "processing_time_ms": 45.3
}
```

## Architecture

```
Browser (React)
    │
    ├── WebSocket (/ws/stream) ──→ FastAPI ──→ FaceProcessor ──→ EmotionDetector
    │                                          (crop upper 60%)   (classify 7 emotions)
    │
    └── REST POST (/api/analyze) ──→ Same pipeline, single image
```

## Tech Stack

- **Backend**: Python, FastAPI, OpenCV, MediaPipe, TensorFlow/Keras
- **Frontend**: React, Tailwind CSS, Recharts, Vite
- **Real-time**: WebSocket (native browser API + FastAPI WebSocket)
- **Face Detection**: MediaPipe Face Detection / Haar Cascade
- **Emotion Model**: Custom CNN (48x48 grayscale) or FER library

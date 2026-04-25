# Food Calorie Estimator

AI-powered food recognition and calorie estimation web application with support for **Uzbek cuisine** alongside international foods.

## Features

- **Food image recognition** — EfficientNetB0 transfer learning classifier (30+ food classes)
- **Uzbek cuisine support** — osh/plov, lagman, manti, samsa, shurpa, dimlama, norin, chuchvara, kabob, non
- **Nutritional analysis** — calories, protein, fat, carbs, fiber per 100g and per portion
- **Portion adjustment** — 0.25x to 3x slider with preset buttons
- **Daily food diary** — log meals with calorie progress bar and macro pie chart
- **Weekly trends** — 7-day calorie bar chart with daily goal line
- **Water tracker** — visual glass counter with quick-add buttons
- **BMI calculator** — Mifflin-St Jeor equation with personalized calorie goals
- **CSV export** — download daily diary as spreadsheet
- **Mock mode** — fully functional demo without trained model

## Food Classes (30)

### Uzbek Cuisine (10)
osh (плов), lagman (лагман), manti (манты), samsa (самса), shurpa (шурпа), dimlama (димлама), norin (норин), chuchvara (чучвара), kabob (кебаб), non (лепёшка)

### International (20)
pizza, burger, sushi, salad, pasta, soup, sandwich, rice, noodles, steak, chicken, fish, eggs, bread, cake, ice_cream, coffee, juice, apple, banana

## Quick Start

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

Open http://localhost:3000

### Docker

```bash
docker-compose up --build
```

## Training a Custom Model

1. Organize dataset by class:
   ```
   dataset/
   ├── train/
   │   ├── osh/     (200+ images)
   │   ├── lagman/  (200+ images)
   │   └── ...
   └── val/
       ├── osh/
       └── ...
   ```

2. Run training:
   ```bash
   cd backend
   python train.py --data_dir ./dataset --epochs 30 --batch_size 32
   ```

3. Model is saved to `backend/models/food_model.h5` automatically.

## Adding New Foods

1. Add entry to `backend/data/nutrition.json`:
   ```json
   "new_food_id": {
     "name_en": "English Name",
     "name_uz": "Название",
     "category": "uzbek",
     "calories": 200,
     "protein": 10.0,
     "fat": 8.0,
     "carbs": 25.0,
     "fiber": 2.0,
     "portion_g": 250,
     "description": "Food description"
   }
   ```

2. Add training images to `dataset/train/new_food_id/` and `dataset/val/new_food_id/`

3. Retrain: `python train.py --data_dir ./dataset`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/recognize` | Upload image, get top-3 predictions |
| GET | `/api/food/{id}` | Get nutrition for a food |
| GET | `/api/foods` | List all foods |
| GET | `/api/foods/search?q=` | Search foods by name |
| POST | `/api/diary` | Add food to diary |
| GET | `/api/diary/today` | Get today's entries + totals |
| GET | `/api/diary/week` | Get 7-day summary |
| DELETE | `/api/diary/{id}` | Delete diary entry |
| GET | `/api/diary/export` | Export diary as CSV |
| POST | `/api/water` | Log water intake |
| GET | `/api/water/today` | Get today's water total |
| POST | `/api/bmi` | Calculate BMI + TDEE |

## Tech Stack

- **Backend:** Python, FastAPI, TensorFlow/Keras, EfficientNetB0, SQLAlchemy/SQLite
- **Frontend:** React, Tailwind CSS, Recharts, Vite
- **Model:** EfficientNetB0 with transfer learning (ImageNet → Food-101 → custom)

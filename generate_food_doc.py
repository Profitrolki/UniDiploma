"""Generate Word document for Diploma Thesis Chapter 3 - Food Calorie Estimator."""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
import os

# Paths
BASE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(BASE, "food-calorie-estimator")
OUTPUT = os.path.join(PROJECT, "Глава_3_Реализация.docx")
IMG1 = os.path.join(PROJECT, "backend", "uploads", "9ffa47eb-623b-4365-ad7c-9e5348b59a1e.jpg")
IMG2 = os.path.join(PROJECT, "backend", "uploads", "f7fca53a-3ade-447f-b339-106c85e02225.jpg")

doc = Document()

# ── Page setup ──
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)


# ── Style helpers ──
def set_paragraph_format(paragraph, spacing=1.5, space_after=Pt(6), space_before=Pt(0)):
    pf = paragraph.paragraph_format
    pf.line_spacing = spacing
    pf.space_after = space_after
    pf.space_before = space_before


def add_heading_text(text, level=1):
    """Add a heading with Times New Roman 14pt bold."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(p, space_before=Pt(12), space_after=Pt(6))
    return p


def add_body(text):
    """Add body text with Times New Roman 14pt, 1.5 spacing."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(p)
    p.paragraph_format.first_line_indent = Cm(1.25)
    return p


def add_body_no_indent(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(p)
    return p


def add_bold_body(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(p)
    return p


def add_code_block(code_text, caption=None):
    """Add a code snippet in Courier New 10pt."""
    if caption:
        p = doc.add_paragraph()
        run = p.add_run(caption)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        set_paragraph_format(p, space_before=Pt(6), space_after=Pt(3))

    for line in code_text.split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Courier New"
        run.font.size = Pt(10)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.left_indent = Cm(0.5)


def add_image_with_caption(img_path, caption_text):
    """Insert an image centered with a caption below."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(img_path, width=Inches(5.5))
    set_paragraph_format(p, space_before=Pt(6), space_after=Pt(3))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run(caption_text)
    run.italic = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(cap, space_after=Pt(12))


def add_bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_paragraph_format(p)
    return p


# ══════════════════════════════════════════════════════
# CHAPTER TITLE
# ══════════════════════════════════════════════════════

title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_p.add_run("ГЛАВА 3. РЕАЛИЗАЦИЯ СИСТЕМЫ ОЦЕНКИ КАЛОРИЙНОСТИ ПРОДУКТОВ ПИТАНИЯ")
run.bold = True
run.font.name = "Times New Roman"
run.font.size = Pt(14)
run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
set_paragraph_format(title_p, space_before=Pt(0), space_after=Pt(18))

# ══════════════════════════════════════════════════════
# 3.1 ОБЗОР ИСПОЛЬЗОВАННЫХ ИНСТРУМЕНТОВ И ТЕХНОЛОГИЙ
# ══════════════════════════════════════════════════════

add_heading_text("3.1 Обзор использованных инструментов и технологий")

add_body(
    "В данном разделе представлен обзор инструментов и технологий, использованных "
    "при разработке системы оценки калорийности продуктов питания с поддержкой "
    "узбекской кухни. Выбор технологического стека обусловлен требованиями к "
    "производительности, масштабируемости и удобству разработки."
)

# ── Backend ──
add_bold_body("Серверная часть (Backend)")

add_body(
    "Python 3.10 -- основной язык программирования проекта. Python был выбран "
    "благодаря обширной экосистеме библиотек для машинного обучения и обработки "
    "данных, а также удобству быстрой разработки серверных приложений."
)

add_body(
    "FastAPI 0.115.6 -- современный асинхронный веб-фреймворк для создания REST API. "
    "FastAPI обеспечивает автоматическую генерацию документации OpenAPI, встроенную "
    "валидацию данных через Pydantic и высокую производительность благодаря "
    "асинхронной обработке запросов на базе ASGI."
)

add_body(
    "TensorFlow >= 2.15.0 -- фреймворк глубокого обучения от Google. TensorFlow "
    "предоставляет мощные инструменты для обучения и развёртывания нейронных сетей, "
    "включая поддержку transfer learning и оптимизацию моделей для продакшн-среды."
)

add_body(
    "EfficientNetB0 -- архитектура свёрточной нейронной сети для классификации "
    "изображений, использующая метод transfer learning. Модель EfficientNetB0 была "
    "выбрана за оптимальное соотношение точности и вычислительной эффективности, "
    "что позволяет выполнять распознавание продуктов питания в реальном времени."
)

add_body(
    "SQLAlchemy 2.0.36 -- ORM (Object-Relational Mapping) для работы с базой данных. "
    "SQLAlchemy обеспечивает удобный объектно-ориентированный доступ к данным, "
    "автоматическое создание схемы базы данных и поддержку транзакций."
)

add_body(
    "SQLite -- лёгкая встраиваемая реляционная база данных. SQLite не требует "
    "отдельного сервера, хранит данные в одном файле и идеально подходит для "
    "приложений с умеренной нагрузкой, таких как персональный дневник питания."
)

add_body(
    "Pydantic 2.10.4 -- библиотека валидации данных на основе аннотаций типов Python. "
    "Pydantic автоматически проверяет входные данные API-запросов, обеспечивая "
    "надёжную обработку пользовательского ввода и генерацию понятных сообщений об ошибках."
)

add_body(
    "Pillow 11.1.0 -- библиотека обработки изображений. Pillow используется для "
    "загрузки, изменения размера и предобработки изображений продуктов питания "
    "перед подачей на вход нейронной сети."
)

add_body(
    "NumPy -- фундаментальная библиотека для научных вычислений в Python. NumPy "
    "обеспечивает эффективную работу с многомерными массивами и применяется для "
    "обработки тензоров изображений и результатов предсказаний модели."
)

# ── Frontend ──
add_bold_body("Клиентская часть (Frontend)")

add_body(
    "React 18.3.1 -- JavaScript-библиотека для построения пользовательских интерфейсов. "
    "React обеспечивает компонентный подход к разработке, виртуальный DOM для "
    "оптимальной производительности и богатую экосистему дополнительных библиотек."
)

add_body(
    "Vite 6.0.6 -- современный инструмент сборки frontend-приложений. Vite "
    "обеспечивает мгновенный запуск сервера разработки благодаря использованию "
    "ES-модулей и оптимизированную сборку для продакшн через Rollup."
)

add_body(
    "Tailwind CSS 3.4.17 -- утилитарный CSS-фреймворк. Tailwind позволяет быстро "
    "создавать адаптивные интерфейсы без написания пользовательских стилей, "
    "что значительно ускоряет процесс разработки и обеспечивает единообразный дизайн."
)

add_body(
    "Recharts 2.15.0 -- библиотека визуализации данных для React. Recharts "
    "используется для построения интерактивных графиков и диаграмм, отображающих "
    "статистику потребления калорий и макронутриентов за неделю."
)

add_body(
    "react-dropzone 14.3.5 -- компонент для drag-and-drop загрузки файлов. "
    "Библиотека обеспечивает удобный интерфейс загрузки изображений продуктов "
    "питания путём перетаскивания файлов или выбора через диалог."
)

add_body(
    "Lucide React -- набор современных SVG-иконок для React. Библиотека "
    "предоставляет лёгкие и настраиваемые иконки, используемые в навигации "
    "и элементах управления приложения."
)

# ── DevOps ──
add_bold_body("DevOps")

add_body(
    "Docker и Docker Compose -- инструменты контейнеризации приложений. Docker "
    "обеспечивает изолированное и воспроизводимое окружение для запуска backend "
    "и frontend компонентов, а Docker Compose упрощает оркестрацию многоконтейнерного "
    "приложения через единый конфигурационный файл."
)

# ══════════════════════════════════════════════════════
# 3.2 ПРОЦЕСС РАЗРАБОТКИ
# ══════════════════════════════════════════════════════

add_heading_text("3.2 Процесс разработки")

add_body(
    "Система оценки калорийности продуктов питания реализована в виде "
    "клиент-серверного приложения с трёхуровневой архитектурой. Серверная часть "
    "построена на FastAPI и отвечает за обработку запросов, классификацию изображений "
    "с помощью нейронной сети EfficientNetB0 и управление данными в базе SQLite. "
    "Клиентская часть реализована на React и обеспечивает интерактивный "
    "пользовательский интерфейс. Все компоненты объединены в единую систему "
    "с помощью Docker Compose."
)

# ── Architecture ──
add_bold_body("Архитектура приложения")

add_body(
    "Приложение состоит из трёх основных компонентов: FastAPI backend (порт 8000), "
    "React frontend (порт 5173) и база данных SQLite. Backend предоставляет REST API "
    "для распознавания продуктов, ведения дневника питания, отслеживания потребления "
    "воды и расчёта индекса массы тела. Frontend взаимодействует с API через HTTP-запросы "
    "и отображает данные в удобном интерфейсе с пятью вкладками."
)

# ── Backend structure ──
add_bold_body("Структура серверной части")

add_body(
    "Серверная часть включает следующие ключевые модули:"
)

add_bullet(
    "main.py -- главный файл приложения, содержащий все API-эндпоинты: "
    "распознавание продуктов (/api/recognize), управление дневником питания "
    "(/api/diary), отслеживание воды (/api/water), расчёт ИМТ (/api/bmi) "
    "и экспорт данных в CSV (/api/diary/export)."
)

add_bullet(
    "classifier.py -- модуль классификации изображений с использованием "
    "EfficientNetB0. Содержит класс FoodClassifier, который загружает обученную "
    "модель и выполняет предсказания с выдачей top-k результатов. При отсутствии "
    "модели переключается в mock-режим для демонстрации."
)

add_bullet(
    "nutrition_db.py -- модуль работы с базой данных нутриентов, загружаемой "
    "из JSON-файла. Предоставляет функции поиска продуктов и расчёта "
    "питательной ценности с учётом размера порции."
)

add_bullet(
    "diary.py -- модуль дневника питания с ORM-моделями SQLAlchemy. Содержит "
    "модели DiaryEntry и WaterEntry, а также функции добавления, удаления записей "
    "и получения суммарной статистики за день и неделю."
)

add_bullet(
    "train.py -- скрипт обучения модели с использованием transfer learning. "
    "Обучение происходит в два этапа: сначала замораживаются все слои базовой модели "
    "и обучается только классификационная голова (30 эпох), затем размораживаются "
    "верхние 20 слоёв для дообучения (10 эпох)."
)

# ── Frontend structure ──
add_bold_body("Структура клиентской части")

add_body(
    "Клиентская часть организована в виде модульных React-компонентов:"
)

add_bullet(
    "App.jsx -- корневой компонент с навигацией по пяти вкладкам: сканер продуктов, "
    "дневник питания, недельный обзор, трекер воды и калькулятор ИМТ."
)

add_bullet(
    "FoodScanner.jsx -- компонент загрузки изображений с поддержкой drag-and-drop, "
    "камеры устройства и текстового поиска по базе продуктов."
)

add_bullet(
    "FoodDiary.jsx -- компонент дневника питания, отображающий дневной список "
    "приёмов пищи и суммарный прогресс по калориям и макронутриентам."
)

add_bullet(
    "WeeklyView.jsx -- компонент недельного обзора с графиками трендов "
    "потребления за последние 7 дней, построенными с помощью Recharts."
)

add_bullet(
    "WaterTracker.jsx -- компонент отслеживания потребления воды с визуальным "
    "индикатором прогресса и возможностью быстрого добавления стандартных объёмов."
)

add_bullet(
    "BMICalculator.jsx -- калькулятор индекса массы тела с расчётом базового метаболизма "
    "по формуле Миффлина-Сан-Жеора и рекомендуемой суточной нормы калорий (TDEE)."
)

add_bullet(
    "NutritionCard.jsx, PortionSelector.jsx, MacroChart.jsx -- вспомогательные "
    "компоненты для отображения информации о нутриентах, выбора размера порции "
    "и построения диаграмм макронутриентов."
)

# ── Food classes ──
add_bold_body("Классы распознаваемых продуктов")

add_body(
    "Система способна распознавать 30 классов продуктов питания, из которых "
    "10 относятся к блюдам узбекской кухни и 20 -- к международной кухне. "
    "Особое внимание было уделено поддержке узбекской кухни, что является "
    "уникальной особенностью данной системы."
)

add_body(
    "Узбекские блюда (10 классов): ош (плов) -- традиционный рисовый плов с бараниной, "
    "морковью и специями; лагман -- суп с домашней лапшой, овощами и мясом; "
    "манты -- паровые пельмени с бараниной и луком; самса -- запечённые пирожки "
    "с мясной начинкой и зирой; шурпа -- наваристый суп из баранины с овощами; "
    "димлама -- тушёное мясо с овощами; норин -- холодная лапша с мелко нарезанной "
    "кониной; чучвара -- маленькие пельмени в бульоне; кабоб (шашлык) -- жареное "
    "на мангале мясо на шампурах; нон (лепёшка) -- традиционный хлеб, "
    "выпеченный в тандыре."
)

add_body(
    "Международные блюда (20 классов): пицца, бургер, суши, салат, паста, суп, "
    "сэндвич, рис, лапша, стейк, курица, рыба, яйца, хлеб, торт, мороженое, "
    "кофе (латте), сок, яблоко и банан."
)

# ── Database schema ──
add_bold_body("Схема базы данных")

add_body(
    "База данных SQLite содержит две таблицы. Таблица diary_entries хранит записи "
    "дневника питания с полями: id (уникальный идентификатор UUID), food_id "
    "(идентификатор продукта), food_name (название), portion_g (вес порции в граммах), "
    "portion_multiplier (множитель порции), calories (калории), protein (белки), "
    "fat (жиры), carbs (углеводы), fiber (клетчатка), meal_type (тип приёма пищи), "
    "entry_date (дата записи) и created_at (время создания)."
)

add_body(
    "Таблица water_entries хранит записи о потреблении воды с полями: id "
    "(уникальный идентификатор), amount_ml (объём в миллилитрах), entry_date "
    "(дата записи) и created_at (время создания). Целевой объём потребления "
    "воды установлен в 2000 мл в сутки."
)

# ── Training ──
add_bold_body("Обучение модели")

add_body(
    "Обучение модели классификации продуктов питания выполняется с использованием "
    "метода transfer learning на базе предобученной сети EfficientNetB0. Процесс "
    "обучения состоит из двух фаз."
)

add_body(
    "На первой фазе все слои базовой модели EfficientNetB0 замораживаются, "
    "и обучается только добавленная классификационная голова, состоящая из слоёв "
    "GlobalAveragePooling2D, Dropout(0.3) и Dense(30, softmax). Обучение выполняется "
    "в течение 30 эпох с оптимизатором Adam и функцией потерь categorical_crossentropy."
)

add_body(
    "На второй фазе размораживаются верхние 20 слоёв базовой модели для точной "
    "настройки (fine-tuning). Дообучение выполняется в течение 10 эпох с пониженной "
    "скоростью обучения (learning rate = 1e-5) для предотвращения разрушения "
    "предобученных весов."
)

# ── BMI ──
add_bold_body("Расчёт индекса массы тела")

add_body(
    "Калькулятор ИМТ использует формулу Миффлина-Сан-Жеора для расчёта "
    "базового метаболизма (BMR). Для мужчин: BMR = 10 * вес(кг) + 6.25 * рост(см) "
    "- 5 * возраст + 5. Для женщин: BMR = 10 * вес(кг) + 6.25 * рост(см) "
    "- 5 * возраст - 161. Далее BMR умножается на коэффициент активности "
    "(от 1.2 для сидячего образа жизни до 1.9 для очень активного) для получения "
    "суточной нормы калорий (TDEE). Система также рассчитывает рекомендуемое "
    "распределение макронутриентов: 25% белки, 30% жиры, 45% углеводы."
)

# ── Water tracking ──
add_bold_body("Отслеживание потребления воды")

add_body(
    "Трекер воды позволяет пользователю фиксировать потребление жидкости "
    "в течение дня. Интерфейс предоставляет кнопки быстрого добавления стандартных "
    "объёмов (стакан, бутылка) и визуальный индикатор прогресса до суточной нормы "
    "в 2000 мл. Данные о потреблении воды сохраняются в таблице water_entries базы "
    "данных SQLite."
)

# ── Code snippets ──
add_bold_body("Ключевые фрагменты исходного кода")

# /api/recognize endpoint
recognize_code = '''@app.post("/api/recognize")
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
            results.append({**pred, "nutrition": nutrition})

    return {
        "image_url": f"/uploads/{image_id}{ext}",
        "predictions": results,
        "is_mock": classifier.is_mock,
    }'''

add_code_block(recognize_code, "Листинг 3.1. Эндпоинт распознавания продуктов (main.py)")

# FoodClassifier class
classifier_code = '''class FoodClassifier:
    """Classifies food images using EfficientNetB0 or falls back to mock."""

    def __init__(self) -> None:
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        """Try loading the trained Keras model."""
        if not MODEL_PATH.exists():
            logger.warning("Model not found at %s - running in MOCK mode.",
                           MODEL_PATH)
            return
        try:
            import tensorflow as tf
            self.model = tf.keras.models.load_model(str(MODEL_PATH))
            logger.info("Food classification model loaded from %s", MODEL_PATH)
        except Exception as e:
            logger.warning("Failed to load model: %s - falling back to mock", e)

    @property
    def is_mock(self) -> bool:
        return self.model is None

    def predict(self, image_path: str, top_k: int = 3) -> list[dict]:
        if self.model is not None:
            return self._predict_real(image_path, top_k)
        return self._predict_mock(top_k)

    def _predict_real(self, image_path: str, top_k: int) -> list[dict]:
        """Run actual EfficientNetB0 inference."""
        import tensorflow as tf
        img = Image.open(image_path).convert("RGB").resize((IMG_SIZE, IMG_SIZE))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        predictions = self.model.predict(img_array, verbose=0)[0]
        top_indices = np.argsort(predictions)[::-1][:top_k]
        results = []
        for idx in top_indices:
            if idx < len(FOOD_CLASSES):
                results.append({
                    "food_id": FOOD_CLASSES[idx],
                    "confidence": round(float(predictions[idx]), 4),
                })
        return results'''

add_code_block(classifier_code, "Листинг 3.2. Класс FoodClassifier (classifier.py)")

# Nutrition JSON
nutrition_code = '''{
  "osh": {
    "name_en": "Osh Palov",
    "name_uz": "Ош / Плов",
    "category": "uzbek",
    "calories": 350,
    "protein": 8.5,
    "fat": 12.0,
    "carbs": 52.0,
    "fiber": 1.8,
    "portion_g": 300,
    "description": "Traditional Uzbek rice pilaf with lamb, carrots, and spices"
  },
  "lagman": {
    "name_en": "Lagman",
    "name_uz": "Лагман",
    "category": "uzbek",
    "calories": 180,
    "protein": 9.0,
    "fat": 7.5,
    "carbs": 20.0,
    "fiber": 2.5,
    "portion_g": 400,
    "description": "Hand-pulled noodle soup with vegetables and meat"
  },
  "manti": {
    "name_en": "Manti",
    "name_uz": "Манты",
    "category": "uzbek",
    "calories": 220,
    "protein": 11.0,
    "fat": 10.0,
    "carbs": 22.0,
    "fiber": 1.2,
    "portion_g": 250,
    "description": "Steamed dumplings filled with spiced lamb and onion"
  },
  "samsa": {
    "name_en": "Samsa",
    "name_uz": "Самса",
    "category": "uzbek",
    "calories": 290,
    "protein": 10.0,
    "fat": 16.0,
    "carbs": 28.0,
    "fiber": 1.5,
    "portion_g": 150,
    "description": "Baked pastry filled with meat, onion, and cumin"
  }
}'''

add_code_block(nutrition_code, "Листинг 3.3. Фрагмент базы данных нутриентов (nutrition.json)")

# DiaryEntry model
diary_code = '''class DiaryEntry(Base):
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
    meal_type = Column(String, default="snack")
    entry_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)


class WaterEntry(Base):
    __tablename__ = "water_entries"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    amount_ml = Column(Integer, nullable=False)
    entry_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)'''

add_code_block(diary_code, "Листинг 3.4. ORM-модели дневника питания (diary.py)")

# ══════════════════════════════════════════════════════
# 3.3 ДЕМОНСТРАЦИЯ РАБОТЫ ПРИЛОЖЕНИЯ
# ══════════════════════════════════════════════════════

add_heading_text("3.3 Демонстрация работы приложения")

add_body(
    "В данном разделе представлена демонстрация работы системы оценки калорийности "
    "продуктов питания. Ниже приведены примеры загруженных изображений продуктов "
    "и описание полного рабочего процесса приложения."
)

# Images
add_image_with_caption(
    IMG1,
    "Рис. 3.1. Пример загруженного изображения блюда для распознавания и оценки калорийности"
)

add_image_with_caption(
    IMG2,
    "Рис. 3.2. Второй пример загруженного изображения продукта питания для анализа нутриентного состава"
)

# Workflow
add_bold_body("Описание рабочего процесса приложения")

add_body(
    "Полный рабочий процесс использования приложения включает следующие этапы:"
)

workflow_steps = [
    "1. Пользователь загружает фотографию блюда через интерфейс drag-and-drop "
    "или делает снимок камерой устройства. Также доступен текстовый поиск "
    "по базе данных продуктов.",

    "2. Загруженное изображение отправляется на сервер, где модель EfficientNetB0 "
    "выполняет классификацию продукта из 30 доступных классов. Изображение "
    "предварительно масштабируется до размера 224x224 пикселей и нормализуется.",

    "3. Система отображает топ-3 предсказания с процентом уверенности для каждого "
    "варианта, позволяя пользователю выбрать наиболее точное соответствие.",

    "4. Пользователь выбирает размер порции с помощью множителя от 0.25x до 3x "
    "от стандартной порции, что позволяет точно учитывать фактический объём "
    "потреблённой пищи.",

    "5. Отображается полная информация о питательной ценности: калории, белки, "
    "жиры, углеводы и клетчатка с учётом выбранного размера порции.",

    "6. Пользователь добавляет распознанное блюдо в дневник питания, указывая "
    "тип приёма пищи (завтрак, обед, ужин или перекус).",

    "7. Дневник питания отображает все записи за текущий день и показывает "
    "суммарный прогресс по калориям и макронутриентам в виде прогресс-баров.",

    "8. Недельный обзор представляет тренды потребления за последние 7 дней "
    "в виде интерактивных графиков, построенных с помощью библиотеки Recharts.",

    "9. Калькулятор индекса массы тела рассчитывает ИМТ, базовый метаболизм "
    "по формуле Миффлина-Сан-Жеора и рекомендуемую суточную норму калорий "
    "с учётом уровня физической активности.",

    "10. Трекер воды отслеживает суточное потребление жидкости с визуальным "
    "индикатором прогресса до нормы в 2000 мл и кнопками быстрого добавления."
]

for step in workflow_steps:
    add_body(step)

# Food classes detail
add_bold_body("Поддержка узбекской кухни")

add_body(
    "Ключевой особенностью разработанной системы является поддержка блюд узбекской "
    "кухни. В базу данных включены 10 традиционных узбекских блюд с подробной "
    "информацией о питательной ценности на стандартную порцию. Для каждого блюда "
    "указаны названия на английском и узбекском языках, калорийность, содержание "
    "белков, жиров, углеводов и клетчатки."
)

add_body(
    "Плов (ош) -- самое знаковое блюдо узбекской кухни. Стандартная порция 300 г "
    "содержит 350 ккал, 8.5 г белка, 12 г жиров и 52 г углеводов. Лагман -- суп "
    "с домашней лапшой, порция 400 г содержит 180 ккал. Манты -- паровые пельмени, "
    "порция 250 г содержит 220 ккал с 11 г белка. Самса -- запечённые пирожки "
    "с мясом, 150 г содержат 290 ккал. Шурпа -- наваристый мясной суп, 450 г "
    "содержат всего 120 ккал. Димлама -- тушёное мясо с овощами, 350 г содержат "
    "140 ккал. Норин -- холодная лапша с кониной, 300 г содержат 250 ккал. "
    "Чучвара -- мелкие пельмени в бульоне, 350 г содержат 190 ккал. Кабоб -- "
    "жареное мясо на шампурах, 200 г содержат 250 ккал и 22 г белка. Нон -- "
    "традиционная лепёшка, 150 г содержат 260 ккал."
)

add_body(
    "Такая детализированная база данных узбекских блюд позволяет пользователям "
    "из Узбекистана и Центральной Азии точно отслеживать свой рацион питания, "
    "что не обеспечивается существующими международными аналогами."
)

# Save
doc.save(OUTPUT)
print(f"Document saved to: {OUTPUT}")
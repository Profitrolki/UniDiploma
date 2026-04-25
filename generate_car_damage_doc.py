"""Generate Word document for diploma thesis Chapter 3 - Car Damage Detector."""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
import os

# ── Paths ──────────────────────────────────────────────────────────────────
BASE = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma/car-damage-detector"
OUTPUT_PATH = os.path.join(BASE, "Глава_3_Реализация.docx")

IMAGE_DIR = os.path.join(BASE, "backend", "uploads")
IMAGES = [
    (
        os.path.join(IMAGE_DIR, "22dbc8c9-49a5-4349-8c57-c62bd05c5f8e_original.jpg"),
        "Рис. 3.1. Оригинальное изображение повреждённого автомобиля, загруженное пользователем для анализа",
    ),
    (
        os.path.join(IMAGE_DIR, "22dbc8c9-49a5-4349-8c57-c62bd05c5f8e_annotated.jpg"),
        "Рис. 3.2. Результат детекции повреждений: система автоматически обнаружила и выделила области повреждений с указанием типа, степени уверенности и уровня серьёзности",
    ),
    (
        os.path.join(IMAGE_DIR, "5c16f466-f87f-4318-a111-e6ebb71a0735_original.jpg"),
        "Рис. 3.3. Второй пример загруженного изображения автомобиля с видимыми повреждениями",
    ),
    (
        os.path.join(IMAGE_DIR, "5c16f466-f87f-4318-a111-e6ebb71a0735_annotated.jpg"),
        "Рис. 3.4. Результат анализа второго изображения с аннотированными областями повреждений и цветовой кодировкой по типу повреждения",
    ),
]

# ── Code snippets (read from disk) ────────────────────────────────────────
def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

main_py = read_file(os.path.join(BASE, "backend", "main.py"))
detector_py = read_file(os.path.join(BASE, "backend", "detector.py"))
schemas_py = read_file(os.path.join(BASE, "backend", "schemas.py"))


def extract_snippet(source: str, start_marker: str, end_marker: str | None = None, lines_after: int = 0) -> str:
    """Extract a code block from source between markers."""
    lines = source.split("\n")
    start_idx = None
    for i, line in enumerate(lines):
        if start_marker in line:
            start_idx = i
            break
    if start_idx is None:
        return f"# Could not find: {start_marker}"

    if end_marker:
        end_idx = None
        for i in range(start_idx + 1, len(lines)):
            if end_marker in lines[i]:
                end_idx = i + 1
                break
        if end_idx is None:
            end_idx = min(start_idx + 40, len(lines))
    else:
        end_idx = start_idx + lines_after

    return "\n".join(lines[start_idx:end_idx])


# Extract specific snippets
snippet_detect_endpoint = extract_snippet(
    main_py,
    '@app.post("/api/detect"',
    "return response",
)

snippet_detector_class = extract_snippet(
    detector_py,
    "def detect(",
    "return self._detect_mock(img_bgr, image_area)",
)

snippet_detect_real = extract_snippet(
    detector_py,
    "def _detect_real(",
    "return annotated, detections",
)

snippet_damage_classes = extract_snippet(
    schemas_py,
    "DAMAGE_CLASSES = {",
    "}",
)
# The end_marker hits the first inner }, so grab until the closing brace
# Re-extract properly
_lines = schemas_py.split("\n")
_start = None
for i, l in enumerate(_lines):
    if "DAMAGE_CLASSES = {" in l:
        _start = i
        break
if _start is not None:
    _end = _start + 1
    brace_count = 1
    while _end < len(_lines) and brace_count > 0:
        brace_count += _lines[_end].count("{") - _lines[_end].count("}")
        _end += 1
    snippet_damage_classes = "\n".join(_lines[_start:_end])

snippet_severity = extract_snippet(
    detector_py,
    "def _area_to_severity",
    "return Severity.HIGH",
)

# ── Document creation ─────────────────────────────────────────────────────
doc = Document()

# ── Page setup ────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

# ── Style helpers ─────────────────────────────────────────────────────────
style_normal = doc.styles["Normal"]
style_normal.font.name = "Times New Roman"
style_normal.font.size = Pt(14)
style_normal.paragraph_format.line_spacing = 1.5
style_normal.paragraph_format.space_after = Pt(0)
style_normal.paragraph_format.space_before = Pt(0)


def add_heading_text(text: str, level: int = 1):
    """Add a heading styled as bold TNR 14pt, not using built-in Heading style."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if level > 1 else WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_body(text: str, bold=False, first_line_indent=True):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.bold = bold
    p.paragraph_format.line_spacing = 1.5
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def add_code_block(code: str, caption: str = ""):
    """Insert a code block in Courier New 10pt."""
    if caption:
        p = doc.add_paragraph()
        run = p.add_run(caption)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.5

    for line in code.strip().split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Courier New"
        run.font.size = Pt(10)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.first_line_indent = Pt(0)

    # small spacer after code
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(6)


def add_image_with_caption(image_path: str, caption: str):
    """Insert an image centered with italic caption."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(image_path, width=Inches(5.5))
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)

    cap_p = doc.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap_p.add_run(caption)
    cap_run.italic = True
    cap_run.font.name = "Times New Roman"
    cap_run.font.size = Pt(12)
    cap_p.paragraph_format.space_after = Pt(12)
    cap_p.paragraph_format.line_spacing = 1.5


def add_bullet(text: str):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    p.style = doc.styles["List Bullet"]
    p.paragraph_format.line_spacing = 1.5
    # Override bullet font too
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
    return p


def add_numbered(text: str):
    p = doc.add_paragraph(style="List Number")
    # clear default run and add ours
    p.clear()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    return p


# ══════════════════════════════════════════════════════════════════════════
# CHAPTER TITLE
# ══════════════════════════════════════════════════════════════════════════
add_heading_text("ГЛАВА 3. РЕАЛИЗАЦИЯ СИСТЕМЫ ДЕТЕКЦИИ ПОВРЕЖДЕНИЙ АВТОМОБИЛЕЙ", level=1)

# ══════════════════════════════════════════════════════════════════════════
# 3.1 Обзор использованных инструментов и технологий
# ══════════════════════════════════════════════════════════════════════════
add_heading_text("3.1 Обзор использованных инструментов и технологий", level=2)

add_body(
    "В данном разделе представлен обзор основных инструментов и технологий, "
    "использованных при разработке системы детекции повреждений автомобилей. "
    "Выбор каждого компонента обусловлен требованиями проекта к производительности, "
    "масштабируемости и удобству разработки."
)

# ── Backend ──
add_heading_text("Серверная часть (Backend)", level=3)

backend_tech = [
    (
        "Python 3.10",
        "Python является одним из наиболее популярных языков программирования для задач машинного обучения "
        "и компьютерного зрения. Богатая экосистема библиотек, включая PyTorch, OpenCV и NumPy, позволяет "
        "быстро реализовывать сложные алгоритмы обработки изображений. Версия 3.10 обеспечивает поддержку "
        "современных возможностей языка, таких как структурное сопоставление шаблонов и улучшенные аннотации типов."
    ),
    (
        "FastAPI 0.115.6",
        "FastAPI - современный асинхронный веб-фреймворк для создания REST API на Python. Он обеспечивает "
        "автоматическую генерацию документации OpenAPI, встроенную валидацию данных через Pydantic и высокую "
        "производительность благодаря асинхронной обработке запросов. FastAPI был выбран за простоту разработки "
        "и минимальное количество шаблонного кода."
    ),
    (
        "YOLOv8 (ultralytics 8.3.57)",
        "YOLOv8 - последняя версия архитектуры YOLO (You Only Look Once) для детекции объектов в реальном "
        "времени. Модель обеспечивает высокую точность обнаружения при минимальных задержках, что критически "
        "важно для интерактивного веб-приложения. Библиотека ultralytics предоставляет удобный API для обучения, "
        "валидации и инференса модели."
    ),
    (
        "OpenCV 4.10.0",
        "OpenCV (Open Source Computer Vision Library) - ведущая библиотека компьютерного зрения с открытым "
        "исходным кодом. В проекте используется для чтения изображений, нанесения аннотаций (bounding boxes) "
        "и сохранения результатов обработки. OpenCV обеспечивает высокую производительность операций с изображениями "
        "благодаря оптимизированным C++ реализациям."
    ),
    (
        "ReportLab 4.2.5",
        "ReportLab - библиотека для программной генерации PDF-документов на Python. Используется для создания "
        "структурированных отчётов о повреждениях автомобиля, включающих аннотированные изображения, таблицы "
        "с описанием повреждений и сводную информацию для страховых компаний."
    ),
    (
        "Pydantic 2.10.4",
        "Pydantic - библиотека для валидации данных и управления настройками с использованием аннотаций типов Python. "
        "В проекте используется для определения схем запросов и ответов API, обеспечивая строгую типизацию и "
        "автоматическую валидацию входных данных."
    ),
    (
        "Pillow 11.1.0",
        "Pillow - форк библиотеки PIL (Python Imaging Library), предоставляющий широкие возможности для обработки "
        "изображений. Используется совместно с OpenCV для различных операций с изображениями, включая изменение "
        "размера и конвертацию форматов."
    ),
    (
        "NumPy",
        "NumPy - фундаментальная библиотека для научных вычислений на Python. Обеспечивает эффективную работу "
        "с многомерными массивами, что необходимо для обработки изображений и взаимодействия с моделями "
        "глубокого обучения."
    ),
]

for name, desc in backend_tech:
    p = doc.add_paragraph()
    run_name = p.add_run(f"{name} — ")
    run_name.bold = True
    run_name.font.name = "Times New Roman"
    run_name.font.size = Pt(14)
    run_desc = p.add_run(desc)
    run_desc.font.name = "Times New Roman"
    run_desc.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ── Frontend ──
add_heading_text("Клиентская часть (Frontend)", level=3)

frontend_tech = [
    (
        "React 18.3.1",
        "React - наиболее популярная JavaScript-библиотека для построения пользовательских интерфейсов, "
        "разработанная компанией Meta. Компонентный подход позволяет создавать переиспользуемые элементы интерфейса, "
        "а виртуальный DOM обеспечивает высокую производительность обновления страницы."
    ),
    (
        "Vite 6.0.6",
        "Vite - современный инструмент сборки фронтенд-приложений, обеспечивающий мгновенный запуск сервера "
        "разработки и быструю горячую замену модулей (HMR). Выбран вместо Webpack за значительно более "
        "высокую скорость сборки и простоту конфигурации."
    ),
    (
        "Tailwind CSS 3.4.17",
        "Tailwind CSS - утилитарный CSS-фреймворк, позволяющий создавать адаптивные интерфейсы непосредственно "
        "в разметке. Подход utility-first значительно ускоряет разработку и обеспечивает единообразный дизайн "
        "без написания пользовательского CSS."
    ),
    (
        "react-dropzone 14.3.5",
        "React Dropzone - компонент для реализации drag-and-drop загрузки файлов в React-приложениях. "
        "Обеспечивает удобный пользовательский опыт при загрузке фотографий повреждённых автомобилей с поддержкой "
        "валидации типов и размеров файлов."
    ),
    (
        "Lucide React",
        "Lucide React - библиотека SVG-иконок для React, являющаяся форком Feather Icons. Предоставляет "
        "широкий набор минималистичных иконок для создания современного пользовательского интерфейса."
    ),
]

for name, desc in frontend_tech:
    p = doc.add_paragraph()
    run_name = p.add_run(f"{name} — ")
    run_name.bold = True
    run_name.font.name = "Times New Roman"
    run_name.font.size = Pt(14)
    run_desc = p.add_run(desc)
    run_desc.font.name = "Times New Roman"
    run_desc.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ── DevOps ──
add_heading_text("Инструменты развёртывания (DevOps)", level=3)

p = doc.add_paragraph()
run_name = p.add_run("Docker & Docker Compose — ")
run_name.bold = True
run_name.font.name = "Times New Roman"
run_name.font.size = Pt(14)
run_desc = p.add_run(
    "Docker обеспечивает контейнеризацию приложения, гарантируя идентичное окружение на всех этапах "
    "разработки и развёртывания. Docker Compose используется для оркестрации многоконтейнерного приложения, "
    "включающего серверную часть (FastAPI), клиентскую часть (React) и обратный прокси-сервер. "
    "Контейнеризация упрощает развёртывание и масштабирование системы."
)
run_desc.font.name = "Times New Roman"
run_desc.font.size = Pt(14)
p.paragraph_format.line_spacing = 1.5
p.paragraph_format.first_line_indent = Cm(1.25)
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ══════════════════════════════════════════════════════════════════════════
# 3.2 Процесс разработки
# ══════════════════════════════════════════════════════════════════════════
add_heading_text("3.2 Процесс разработки", level=2)

add_body(
    "Разработка системы детекции повреждений автомобилей велась поэтапно с применением "
    "итеративного подхода. В данном разделе описана архитектура системы, структура кода "
    "и ключевые технические решения."
)

# ── Architecture ──
add_heading_text("3.2.1 Архитектура системы", level=3)

add_body(
    "Система построена по клиент-серверной архитектуре и состоит из двух основных компонентов: "
    "серверной части на базе FastAPI и клиентской части на базе React. Взаимодействие между "
    "компонентами осуществляется через REST API. Оркестрация контейнеров выполняется с помощью "
    "Docker Compose, что обеспечивает простоту развёртывания и изоляцию компонентов."
)

add_body(
    "Серверная часть отвечает за приём изображений, запуск нейросетевого анализа через YOLOv8, "
    "нанесение аннотаций на изображения и генерацию PDF-отчётов. Клиентская часть предоставляет "
    "пошаговый интерфейс (stepper) из трёх этапов: загрузка изображений, просмотр результатов "
    "детекции и скачивание отчёта."
)

# ── Backend structure ──
add_heading_text("3.2.2 Структура серверной части", level=3)

add_body("Серверная часть организована в виде следующих модулей:")

modules = [
    ("main.py", "определяет API-эндпоинты для загрузки изображений, детекции повреждений, "
     "генерации отчётов и получения информации о заявках"),
    ("detector.py", "реализует класс DamageDetector, выполняющий инференс модели YOLOv8, "
     "классификацию повреждений по типу и серьёзности, а также нанесение аннотаций на изображения"),
    ("schemas.py", "содержит Pydantic-модели для валидации данных, определение типов повреждений, "
     "уровней серьёзности и словарь классов повреждений"),
    ("report_generator.py", "генерирует PDF-отчёты для страховых компаний с аннотированными "
     "изображениями и таблицами повреждений"),
]

for mod_name, mod_desc in modules:
    p = doc.add_paragraph()
    run_name = p.add_run(f"{mod_name} — ")
    run_name.bold = True
    run_name.font.name = "Times New Roman"
    run_name.font.size = Pt(14)
    run_desc = p.add_run(mod_desc)
    run_desc.font.name = "Times New Roman"
    run_desc.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ── Frontend structure ──
add_heading_text("3.2.3 Структура клиентской части", level=3)

add_body("Клиентская часть построена на компонентной архитектуре React и включает следующие компоненты:")

fe_modules = [
    ("App.jsx", "главный компонент приложения, реализующий пошаговый интерфейс (stepper) "
     "с тремя этапами: загрузка изображений, просмотр результатов и генерация отчёта"),
    ("ImageUploader.jsx", "компонент для загрузки фотографий через drag-and-drop интерфейс "
     "с поддержкой множественной загрузки до 5 изображений"),
    ("DamageViewer.jsx", "компонент для отображения аннотированных изображений с результатами детекции"),
    ("DamageSummary.jsx", "компонент сводной информации о найденных повреждениях с группировкой по типу и серьёзности"),
    ("ReportDownload.jsx", "компонент для генерации и скачивания PDF-отчёта для страховой компании"),
]

for mod_name, mod_desc in fe_modules:
    p = doc.add_paragraph()
    run_name = p.add_run(f"{mod_name} — ")
    run_name.bold = True
    run_name.font.name = "Times New Roman"
    run_name.font.size = Pt(14)
    run_desc = p.add_run(mod_desc)
    run_desc.font.name = "Times New Roman"
    run_desc.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ── Detection pipeline ──
add_heading_text("3.2.4 Конвейер детекции повреждений", level=3)

add_body(
    "Конвейер обработки изображений включает несколько последовательных этапов: загрузка "
    "изображения через REST API, инференс модели YOLOv8 для обнаружения повреждений, "
    "нанесение bounding box аннотаций на изображение и классификация каждого повреждения "
    "по типу и степени серьёзности."
)

add_body("Система распознаёт 7 типов повреждений автомобиля:")

damage_classes = [
    "Царапина (Scratch)",
    "Вмятина (Dent)",
    "Разбитое стекло (Broken Glass)",
    "Разбитая фара (Broken Lamp)",
    "Спущенная шина (Flat Tire)",
    "Повреждение бампера (Bumper Damage)",
    "Повреждение кузова (Body Panel Damage)",
]

for dc in damage_classes:
    add_bullet(dc)

add_body(
    "Каждое обнаруженное повреждение классифицируется по трём уровням серьёзности на основе "
    "процента площади изображения, занимаемого повреждением:"
)

severity_items = [
    "LOW (низкий) — площадь повреждения менее 2% от общей площади изображения",
    "MEDIUM (средний) — площадь повреждения от 2% до 6%",
    "HIGH (высокий) — площадь повреждения 6% и более",
]
for si in severity_items:
    add_bullet(si)

# ── Code snippets ──
add_heading_text("3.2.5 Ключевые фрагменты исходного кода", level=3)

add_body(
    "Ниже представлены ключевые фрагменты исходного кода, иллюстрирующие основные "
    "компоненты системы."
)

add_body("Словарь классов повреждений (schemas.py):", bold=True)
add_code_block(snippet_damage_classes)

add_body("Эндпоинт API для детекции повреждений (main.py):", bold=True)
add_code_block(snippet_detect_endpoint)

add_body("Метод детекции класса DamageDetector (detector.py):", bold=True)
add_code_block(snippet_detector_class)

add_body("Метод инференса YOLOv8 (detector.py):", bold=True)
add_code_block(snippet_detect_real)

add_body("Метод классификации серьёзности повреждения (detector.py):", bold=True)
add_code_block(snippet_severity)

add_body(
    "Как видно из представленного кода, система использует словарь DAMAGE_CLASSES для "
    "сопоставления индексов классов модели YOLOv8 с названиями типов повреждений на русском "
    "и английском языках, а также цветами для аннотаций. Эндпоинт /api/detect принимает "
    "загруженное изображение, выполняет валидацию типа и размера файла, запускает детекцию "
    "и возвращает аннотированное изображение с информацией о найденных повреждениях."
)

add_body(
    "Класс DamageDetector реализует паттерн «Стратегия»: при наличии обученной модели YOLOv8 "
    "выполняется реальный инференс, а при её отсутствии система переключается в демонстрационный "
    "режим с генерацией синтетических результатов. Метод _detect_real выполняет инференс модели, "
    "извлекает координаты bounding box, класс и уверенность для каждого обнаруженного объекта, "
    "после чего вычисляет процент площади и определяет уровень серьёзности повреждения."
)

add_body(
    "Генерация PDF-отчётов реализована в модуле report_generator.py с использованием библиотеки "
    "ReportLab. Отчёт включает аннотированные изображения, таблицу с описанием каждого "
    "повреждения (тип, уверенность модели, серьёзность, процент площади) и сводную информацию "
    "о заявке."
)

# ══════════════════════════════════════════════════════════════════════════
# 3.3 Демонстрация работы приложения
# ══════════════════════════════════════════════════════════════════════════
add_heading_text("3.3 Демонстрация работы приложения", level=2)

add_body(
    "В данном разделе представлена демонстрация работы системы детекции повреждений автомобилей "
    "на реальных примерах. Приведены оригинальные изображения, загруженные пользователем, "
    "и результаты автоматического анализа системой."
)

# ── Images ──
for img_path, caption in IMAGES:
    add_image_with_caption(img_path, caption)

# ── Workflow description ──
add_heading_text("Описание рабочего процесса", level=3)

add_body(
    "Полный рабочий процесс взаимодействия пользователя с системой детекции повреждений "
    "автомобилей включает следующие этапы:"
)

workflow_steps = [
    "Пользователь загружает фотографию повреждённого автомобиля через drag-and-drop интерфейс "
    "веб-приложения. Поддерживаются форматы JPEG, PNG и WebP, максимальный размер файла составляет 10 МБ.",

    "Клиентская часть приложения отправляет изображение на сервер через REST API эндпоинт "
    "/api/detect с использованием multipart/form-data.",

    "Серверная часть сохраняет оригинальное изображение и передаёт его модели YOLOv8 для анализа. "
    "Модель обрабатывает изображение и возвращает список обнаруженных объектов с координатами "
    "bounding box и уверенностью.",

    "Каждое обнаруженное повреждение классифицируется по одному из 7 типов (царапина, вмятина, "
    "разбитое стекло, разбитая фара, спущенная шина, повреждение бампера, повреждение кузова) "
    "и по уровню серьёзности (низкий, средний, высокий) на основе площади повреждения.",

    "На изображение наносятся аннотации: цветные bounding box вокруг каждого повреждения с "
    "указанием типа, уверенности модели и уровня серьёзности. Аннотированное изображение "
    "сохраняется на сервере и отправляется обратно клиенту.",

    "Пользователь может загрузить до 5 изображений в рамках одной страховой заявки, что позволяет "
    "зафиксировать повреждения автомобиля с разных ракурсов. Все изображения привязываются к "
    "единому идентификатору заявки (claim_id).",

    "После завершения загрузки и анализа всех изображений пользователь может сгенерировать "
    "PDF-отчёт для страховой компании. Отчёт включает все аннотированные изображения, подробную "
    "таблицу повреждений и сводную информацию о заявке.",
]

for i, step in enumerate(workflow_steps, 1):
    p = doc.add_paragraph()
    run = p.add_run(f"{i}. {step}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

add_body(
    "Таким образом, разработанная система обеспечивает полный цикл обработки страховых заявок: "
    "от загрузки фотографий повреждённого автомобиля до генерации структурированного отчёта "
    "для страховой компании. Использование нейросетевой модели YOLOv8 позволяет автоматизировать "
    "процесс оценки повреждений, снижая влияние человеческого фактора и ускоряя обработку заявок."
)

# ── Save ──────────────────────────────────────────────────────────────────
doc.save(OUTPUT_PATH)
print(f"Document saved to: {OUTPUT_PATH}")

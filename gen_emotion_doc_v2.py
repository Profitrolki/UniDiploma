"""
Generate Chapter 3 (Реализация) for the Emotion Mask Detector diploma thesis.
Outputs a Word document with 20+ pages of Russian text, code snippets, screenshots, and tables.
"""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import os

# ── Paths ──
BASE = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma"
OUT = os.path.join(BASE, "emotion-mask-detector", "Глава_3_Реализация.docx")
SCREENSHOTS = os.path.join(BASE, "screenshots")
UPLOADS = os.path.join(BASE, "emotion-mask-detector", "backend", "uploads")

doc = Document()

# ── Page setup ──
for section in doc.sections:
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)

# ── Style helpers ──

def set_font(run, name="Times New Roman", size=14, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    # Force font for Cyrillic
    r = run._element
    rPr = r.find(qn('w:rPr'))
    if rPr is None:
        rPr = parse_xml(f'<w:rPr {nsdecls("w")}></w:rPr>')
        r.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:eastAsia="{name}" w:cs="{name}"/>')
        rPr.insert(0, rFonts)
    else:
        rFonts.set(qn('w:eastAsia'), name)
        rFonts.set(qn('w:cs'), name)


def set_spacing(paragraph, before=0, after=0, line=1.5):
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    from docx.shared import Pt as _Pt
    pf.line_spacing = line


def add_heading_styled(text, level=1):
    """Add a heading with Times New Roman formatting."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    if level == 0:
        set_font(run, size=16, bold=True)
    elif level == 1:
        set_font(run, size=16, bold=True)
    else:
        set_font(run, size=14, bold=True)
    set_spacing(p, before=12, after=6, line=1.5)
    return p


def add_body(text, bold=False, indent_first=True):
    """Add a body paragraph with Times New Roman 14pt, 1.5 spacing."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_font(run, size=14, bold=bold)
    set_spacing(p, before=0, after=0, line=1.5)
    if indent_first:
        p.paragraph_format.first_line_indent = Cm(1.25)
    return p


def add_code(code_text, caption=None):
    """Add a code block with Courier New 10pt and gray background."""
    if caption:
        p = doc.add_paragraph()
        run = p.add_run(caption)
        set_font(run, size=12, bold=False, italic=True)
        set_spacing(p, before=6, after=3, line=1.0)

    for line in code_text.strip().split('\n'):
        p = doc.add_paragraph()
        run = p.add_run(line if line else ' ')
        set_font(run, name="Courier New", size=10)
        set_spacing(p, before=0, after=0, line=1.0)
        # Gray background shading
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F0F0F0" w:val="clear"/>')
        p._element.find(qn('w:pPr'))
        pPr = p._element.find(qn('w:pPr'))
        if pPr is None:
            pPr = parse_xml(f'<w:pPr {nsdecls("w")}></w:pPr>')
            p._element.insert(0, pPr)
        pPr.append(shading)


def add_image(path, caption, width=Inches(5.5)):
    """Add an image centered with a caption below."""
    if not os.path.exists(path):
        add_body(f"[Изображение не найдено: {path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=width)
    set_spacing(p, before=6, after=3, line=1.0)

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption)
    set_font(r, size=12, italic=True)
    set_spacing(cap, before=3, after=6, line=1.0)


def add_table(headers, rows):
    """Add a formatted table."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Header row
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        set_font(run, size=12, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="D9E2F3" w:val="clear"/>')
        cell._element.find(qn('w:tcPr')).append(shading)

    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            set_font(run, size=12)

    # Add spacing after table
    doc.add_paragraph()


def add_empty_lines(n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        set_spacing(p, before=0, after=0, line=1.5)


# ═══════════════════════════════════════════════════════════════════════
#  CHAPTER TITLE
# ═══════════════════════════════════════════════════════════════════════

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("ГЛАВА 3. РЕАЛИЗАЦИЯ СИСТЕМЫ РАСПОЗНАВАНИЯ ЭМОЦИЙ ЧЕРЕЗ МЕДИЦИНСКИЕ МАСКИ")
set_font(run, size=16, bold=True)
set_spacing(p, before=0, after=12, line=1.5)

add_body(
    "В данной главе подробно рассматривается практическая реализация системы "
    "распознавания эмоций через медицинские маски. Описываются использованные "
    "инструменты и технологии, архитектура приложения, особенности разработки "
    "серверной и клиентской частей, алгоритм распознавания эмоций, а также "
    "приводятся результаты тестирования и демонстрация работы приложения."
)

# ═══════════════════════════════════════════════════════════════════════
#  3.1 Инструменты и технологии
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.1 Обзор использованных инструментов и технологий", level=1)

add_body(
    "Для реализации системы распознавания эмоций через медицинские маски был использован "
    "широкий набор современных инструментов и технологий. Выбор каждой технологии обусловлен "
    "конкретными техническими требованиями проекта, включая необходимость обработки "
    "изображений в реальном времени, построения нейронных сетей для классификации эмоций, "
    "а также создания интерактивного веб-интерфейса для взаимодействия с пользователем."
)

# --- Серверная часть ---
add_heading_styled("3.1.1 Серверная часть (Backend)", level=2)

add_body(
    "Python 3.10 был выбран в качестве основного языка программирования для серверной части "
    "приложения. Python является одним из наиболее популярных языков для задач машинного "
    "обучения и компьютерного зрения благодаря обширной экосистеме библиотек. Версия 3.10 "
    "предоставляет улучшенную поддержку типов данных, включая оператор match/case для "
    "структурного сопоставления с образцом, а также улучшенные сообщения об ошибках. "
    "Кроме того, Python 3.10 обеспечивает полную совместимость с TensorFlow и MediaPipe, "
    "что критически важно для работы нейросетевых моделей."
)

add_body(
    "FastAPI версии 0.115.6 используется в качестве веб-фреймворка для создания REST API "
    "и WebSocket соединений. FastAPI является одним из самых производительных Python-фреймворков, "
    "основанным на стандартах ASGI (Asynchronous Server Gateway Interface). В отличие от Flask, "
    "который работает синхронно и требует дополнительных расширений для WebSocket, FastAPI "
    "изначально поддерживает асинхронную обработку запросов и WebSocket-соединения. По сравнению "
    "с Django, FastAPI значительно легче и быстрее, так как не включает ORM, систему шаблонов "
    "и административную панель, которые избыточны для данного проекта. FastAPI автоматически "
    "генерирует документацию OpenAPI (Swagger), что упрощает тестирование и интеграцию API."
)

add_body(
    "TensorFlow/Keras версии 2.15.0 и выше применяется для построения и обучения свёрточной "
    "нейронной сети (CNN) для классификации эмоций. TensorFlow является одним из двух ведущих "
    "фреймворков глубокого обучения наряду с PyTorch. Выбор TensorFlow обусловлен несколькими "
    "факторами: встроенная высокоуровневая API Keras упрощает определение архитектуры моделей, "
    "TensorFlow Lite позволяет оптимизировать модели для развёртывания на устройствах с "
    "ограниченными ресурсами, а также TensorFlow обеспечивает лучшую интеграцию с экосистемой "
    "Google (MediaPipe, TensorFlow.js). PyTorch, хотя и предпочтителен для исследований, "
    "требует дополнительных шагов для развёртывания в продакшн-среде."
)

add_body(
    "MediaPipe версии 0.10.21 используется для обнаружения лиц на изображениях и видеокадрах. "
    "MediaPipe - это фреймворк от Google для построения конвейеров обработки мультимедийных "
    "данных. Модуль Face Detection в MediaPipe обеспечивает высокую точность и скорость "
    "обнаружения лиц, работая в реальном времени даже на CPU. По сравнению с dlib, MediaPipe "
    "работает значительно быстрее и не требует компиляции C++ расширений. В отличие от MTCNN "
    "(Multi-task Cascaded Convolutional Networks), MediaPipe обеспечивает более стабильную "
    "работу при различных углах наклона лица и условиях освещения. Модель MediaPipe поддерживает "
    "два режима: short-range (до 2 метров, оптимальный для веб-камеры) и full-range (до 5 метров)."
)

add_body(
    "OpenCV (Open Source Computer Vision Library) версии 4.10.0 применяется для обработки "
    "изображений и видео. OpenCV предоставляет функции для чтения, записи и преобразования "
    "изображений, а также включает классический каскадный классификатор Хаара для обнаружения "
    "лиц, который используется в качестве резервного метода при недоступности MediaPipe. "
    "Библиотека также обеспечивает рисование аннотаций (рамки, текст, линии) на обработанных "
    "изображениях для визуализации результатов детекции."
)

add_body(
    "FER (Facial Expression Recognition) версии 22.5.1 представляет собой предобученную "
    "библиотеку для распознавания эмоций на лицах. FER включает в себя готовую модель, "
    "обученную на датасете FER-2013, и способна классифицировать 7 базовых эмоций: angry "
    "(злость), disgust (отвращение), fear (страх), happy (счастье), neutral (нейтральный), "
    "sad (грусть) и surprise (удивление). FER используется в системе как промежуточный "
    "вариант обнаружения эмоций, когда пользовательская обученная модель недоступна, "
    "обеспечивая работоспособность системы из коробки без необходимости предварительного обучения."
)

add_body(
    "NumPy является фундаментальной библиотекой для работы с многомерными массивами и "
    "матричными операциями в Python. В проекте NumPy используется для манипуляции с данными "
    "изображений, которые представляются в виде массивов пикселей, а также для математических "
    "операций при нормализации и предобработке данных перед подачей в нейронную сеть. "
    "Pillow версии 11.1.0 дополняет возможности обработки изображений, предоставляя "
    "удобные функции для чтения и сохранения файлов различных форматов (JPEG, PNG, WebP)."
)

add_body(
    "Websockets версии 12.0 обеспечивает поддержку протокола WebSocket для двунаправленной "
    "связи в реальном времени между клиентом и сервером. WebSocket позволяет серверу отправлять "
    "данные клиенту без повторных HTTP-запросов, что критически важно для потоковой передачи "
    "видеокадров и результатов анализа эмоций с минимальной задержкой. В отличие от polling "
    "или long-polling подходов, WebSocket обеспечивает постоянное соединение с накладными "
    "расходами менее 2 байт на кадр после установления соединения."
)

add_body(
    "Uvicorn версии 0.34.0 служит ASGI-сервером для запуска FastAPI приложения. Uvicorn "
    "основан на uvloop и httptools, что обеспечивает высокую производительность обработки "
    "HTTP и WebSocket запросов. Uvicorn поддерживает горячую перезагрузку при разработке "
    "и масштабирование через запуск нескольких worker-процессов в продакшн-режиме."
)

# --- Клиентская часть ---
add_heading_styled("3.1.2 Клиентская часть (Frontend)", level=2)

add_body(
    "React версии 18.3.1 выбран в качестве основного фреймворка для построения пользовательского "
    "интерфейса. React является наиболее популярной JavaScript-библиотекой для создания "
    "интерактивных веб-приложений, разработанной компанией Meta (ранее Facebook). По сравнению "
    "с Vue.js, React предоставляет более гибкую архитектуру и обширную экосистему компонентов. "
    "В отличие от Angular, React не навязывает строгую структуру проекта и имеет более низкий "
    "порог вхождения. React 18 включает механизм concurrent rendering, который обеспечивает "
    "плавное обновление интерфейса даже при интенсивном потоке данных от WebSocket."
)

add_body(
    "Vite версии 6.0.6 используется в качестве инструмента сборки и сервера разработки. "
    "Vite значительно превосходит Webpack по скорости благодаря использованию нативных "
    "ES-модулей и esbuild для предварительной обработки зависимостей. Время холодного "
    "старта сервера разработки с Vite составляет менее секунды, тогда как Webpack может "
    "требовать десятки секунд для крупных проектов. Vite также обеспечивает мгновенную "
    "горячую замену модулей (HMR) при изменении исходного кода."
)

add_body(
    "Tailwind CSS версии 3.4.17 применяется для стилизации пользовательского интерфейса. "
    "Tailwind предоставляет утилитарный подход к CSS, где стили формируются комбинацией "
    "атомарных CSS-классов непосредственно в HTML-разметке. Это устраняет необходимость "
    "написания отдельных CSS-файлов и обеспечивает консистентный дизайн. В проекте "
    "используется тёмная тема (dark theme) с оттенками серого (gray-900, gray-800) и "
    "фиолетовыми акцентами (violet-600), что создаёт современный и профессиональный вид."
)

add_body(
    "Recharts версии 2.15.0 используется для визуализации данных об эмоциях в виде "
    "интерактивных графиков. Библиотека построена на основе React и D3.js и предоставляет "
    "компоненты для создания RadarChart (радарная диаграмма распределения эмоций) и AreaChart "
    "(диаграмма изменения эмоций во времени). Recharts выбран благодаря нативной интеграции "
    "с React и поддержке адаптивных графиков через компонент ResponsiveContainer."
)

add_body(
    "React-dropzone версии 15.0.0 обеспечивает функциональность drag-and-drop загрузки "
    "изображений. Библиотека предоставляет хуки useDropzone для создания зоны перетаскивания "
    "файлов с поддержкой фильтрации по типу файла (JPEG, PNG, WebP) и ограничения размера "
    "(до 10 МБ). Lucide React предоставляет набор SVG-иконок (Video, Upload, Activity, Eye) "
    "для элементов пользовательского интерфейса."
)

# --- Инфраструктура ---
add_heading_styled("3.1.3 Инфраструктура", level=2)

add_body(
    "Docker и Docker Compose используются для контейнеризации и оркестрации компонентов "
    "приложения. Docker позволяет упаковать серверную и клиентскую части со всеми "
    "зависимостями в изолированные контейнеры, что обеспечивает воспроизводимость среды "
    "выполнения на любой платформе. Docker Compose описывает конфигурацию многоконтейнерного "
    "приложения в формате YAML, определяя два сервиса: backend (порт 8000) и frontend "
    "(порт 3000) с настройкой томов для моделей и загруженных файлов."
)

add_heading_styled("Таблица 3.1. Используемые технологии и инструменты", level=2)

add_table(
    ["Технология", "Версия", "Назначение"],
    [
        ["Python", "3.10", "Основной язык серверной части"],
        ["FastAPI", "0.115.6", "Веб-фреймворк (REST API + WebSocket)"],
        ["TensorFlow/Keras", ">= 2.15.0", "Глубокое обучение, CNN для эмоций"],
        ["MediaPipe", "0.10.21", "Обнаружение лиц в реальном времени"],
        ["OpenCV", "4.10.0", "Обработка изображений, Haar Cascade"],
        ["FER", "22.5.1", "Предобученное распознавание эмоций"],
        ["NumPy", ">= 1.26.0", "Работа с массивами и матрицами"],
        ["Pillow", "11.1.0", "Обработка графических файлов"],
        ["Websockets", "12.0", "Протокол реального времени"],
        ["Uvicorn", "0.34.0", "ASGI-сервер"],
        ["React", "18.3.1", "UI-фреймворк клиентской части"],
        ["Vite", "6.0.6", "Инструмент сборки"],
        ["Tailwind CSS", "3.4.17", "Утилитарная CSS-стилизация"],
        ["Recharts", "2.15.0", "Визуализация данных (графики)"],
        ["react-dropzone", "15.0.0", "Drag-and-drop загрузка файлов"],
        ["Lucide React", "0.468.0", "SVG-иконки"],
        ["Docker", "-", "Контейнеризация"],
        ["Docker Compose", "3.9", "Оркестрация контейнеров"],
    ],
)

# ═══════════════════════════════════════════════════════════════════════
#  3.2 Архитектура приложения
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.2 Архитектура приложения", level=1)

add_body(
    "Система распознавания эмоций через медицинские маски построена на основе клиент-серверной "
    "архитектуры с использованием двух протоколов взаимодействия: REST API для загрузки и "
    "анализа статических изображений и WebSocket для потоковой обработки видеокадров с "
    "веб-камеры в реальном времени. Такая двойная архитектура обеспечивает гибкость "
    "использования системы в различных сценариях."
)

add_heading_styled("3.2.1 Общая архитектура", level=2)

add_body(
    "Приложение состоит из двух основных компонентов: серверной части (Backend), реализованной "
    "на Python с использованием FastAPI, и клиентской части (Frontend), построенной на React. "
    "Серверная часть отвечает за обнаружение лиц, извлечение верхней области лица, классификацию "
    "эмоций с помощью нейронной сети и аннотирование изображений. Клиентская часть предоставляет "
    "пользовательский интерфейс для взаимодействия с системой, включая захват видео с веб-камеры, "
    "загрузку изображений и отображение результатов анализа в виде графиков и диаграмм."
)

add_heading_styled("3.2.2 Модули серверной части", level=2)

add_body(
    "Серверная часть состоит из четырёх основных модулей, каждый из которых выполняет "
    "определённую функцию в конвейере обработки:"
)

add_body(
    "1. main.py - главный модуль приложения, содержащий определение FastAPI-приложения, "
    "REST-эндпоинт /api/analyze для анализа загруженных изображений, WebSocket-эндпоинт "
    "/ws/stream для потоковой обработки видео, эндпоинт /api/health для проверки статуса "
    "системы, а также функцию _process_frame(), которая координирует конвейер обработки."
)

add_body(
    "2. face_processor.py - модуль обнаружения и обработки лиц, содержащий класс FaceProcessor "
    "с поддержкой двух бэкендов (MediaPipe и Haar Cascade), извлечение верхней области лица "
    "(60% от ограничивающей рамки) и рисование аннотаций с цветовой кодировкой эмоций."
)

add_body(
    "3. emotion_detector.py - модуль классификации эмоций, содержащий класс EmotionDetector "
    "с тремя методами предсказания (пользовательская Keras-модель, FER-библиотека и "
    "mock-режим), маппинг 7 эмоций на эмодзи и форматирование результатов."
)

add_body(
    "4. train.py - скрипт обучения модели, содержащий определение архитектуры CNN "
    "(4 свёрточных блока: 64, 128, 256, 512 фильтров), функцию предобработки датасета "
    "для имитации масок и конфигурацию процесса обучения с аугментацией данных."
)

add_heading_styled("3.2.3 Компоненты клиентской части", level=2)

add_body(
    "Клиентская часть построена на основе компонентной архитектуры React и включает "
    "пять основных компонентов:"
)

add_body(
    "App.jsx - корневой компонент приложения, управляющий глобальным состоянием "
    "(текущий режим работы, результаты детекции, история распознаваний, метрики "
    "производительности) и координирующий взаимодействие между дочерними компонентами."
)

add_body(
    "WebcamCapture.jsx - компонент захвата видео с веб-камеры, устанавливающий "
    "WebSocket-соединение с сервером и отправляющий кадры с частотой примерно 2 FPS "
    "(интервал 500 мс между кадрами) для обеспечения баланса между отзывчивостью и нагрузкой."
)

add_body(
    "ImageUpload.jsx - компонент загрузки изображений с поддержкой drag-and-drop, "
    "фильтрацией типов файлов (JPEG, PNG, WebP), ограничением размера 10 МБ и "
    "отображением аннотированного результата после анализа."
)

add_body(
    "EmotionDisplay.jsx - компонент отображения результатов, включающий радарную "
    "диаграмму распределения всех 7 эмоций, индикатор доминирующей эмоции с эмодзи, "
    "полосы уверенности для каждой эмоции и индикатор режима работы (маска/полное лицо)."
)

add_body(
    "ResultHistory.jsx - компонент истории детекций, отображающий временную диаграмму "
    "изменения эмоций (AreaChart) и полосу последних 10 распознаваний с эмодзи и "
    "процентом уверенности."
)

add_heading_styled("3.2.4 Потоки данных", level=2)

add_body(
    "В режиме веб-камеры данные передаются следующим образом: компонент WebcamCapture "
    "захватывает кадр с помощью HTML5 Canvas API, кодирует его в формат JPEG base64, "
    "отправляет через WebSocket на сервер вместе с параметром masked_mode. Сервер "
    "декодирует кадр, обнаруживает лица с помощью FaceProcessor, классифицирует "
    "эмоции через EmotionDetector и отправляет обратно JSON с результатами анализа "
    "и аннотированным кадром в формате base64."
)

add_body(
    "В режиме загрузки изображения компонент ImageUpload отправляет файл через "
    "HTTP POST запрос на эндпоинт /api/analyze с параметром masked_mode. Сервер "
    "обрабатывает изображение аналогичным образом, сохраняет аннотированное "
    "изображение в директорию uploads и возвращает JSON с URL аннотированного "
    "изображения, данными о лицах и временем обработки."
)

add_heading_styled("Таблица 3.2. API-эндпоинты системы", level=2)

add_table(
    ["Тип", "URL", "Описание"],
    [
        ["WebSocket", "/ws/stream", "Потоковая обработка видеокадров в реальном времени"],
        ["POST", "/api/analyze", "Загрузка и анализ одного изображения"],
        ["GET", "/api/health", "Проверка статуса системы и активных бэкендов"],
        ["Static", "/uploads/*", "Доступ к аннотированным изображениям"],
    ],
)

# ═══════════════════════════════════════════════════════════════════════
#  3.3 Серверная часть
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.3 Разработка серверной части", level=1)

add_body(
    "Серверная часть приложения реализует полный конвейер обработки изображений: от приёма "
    "входных данных через API до возврата результатов классификации эмоций. В данном разделе "
    "подробно рассматривается реализация каждого модуля с примерами исходного кода."
)

# --- face_processor.py ---
add_heading_styled("3.3.1 Модуль обнаружения лиц (face_processor.py)", level=2)

add_body(
    "Модуль face_processor.py реализует класс FaceProcessor, отвечающий за обнаружение лиц "
    "на изображениях и извлечение верхней области лица для анализа эмоций через маску. "
    "Ключевой константой модуля является UPPER_FACE_RATIO = 0.60, определяющая долю "
    "ограничивающей рамки лица, которая соответствует верхней части лица (лоб, брови, глаза). "
    "Значение 60% выбрано на основе антропометрических данных: верхние 60% лица содержат "
    "все ключевые признаки эмоций, видимые над медицинской маской."
)

add_code('''"""
Face detection and upper-face cropping for masked emotion recognition.
"""

from __future__ import annotations
import logging
from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np

logger = logging.getLogger(__name__)

HAAR_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

# Upper face ratio: we keep the top 60% of the detected face bounding box.
# This isolates forehead + eyebrows + eyes, excluding nose and mouth (mask area).
UPPER_FACE_RATIO = 0.60

# Minimum face size relative to image dimensions to filter noise
MIN_FACE_FRACTION = 0.05


@dataclass
class FaceRegion:
    """Represents a detected face and its upper portion."""
    x: int
    y: int
    w: int
    h: int
    upper_face: np.ndarray
    full_face: np.ndarray
    confidence: float = 1.0''', caption="Листинг 3.1. Константы и структура данных FaceRegion")

add_body(
    "Класс FaceRegion представляет собой датакласс, хранящий координаты ограничивающей "
    "рамки лица (x, y, w, h), обрезанное изображение верхней части лица (upper_face), "
    "полное изображение лица (full_face) и степень уверенности детектора (confidence). "
    "Использование датакласса обеспечивает чистоту кода и автоматическую генерацию "
    "методов __init__, __repr__ и __eq__."
)

add_body(
    "Класс FaceProcessor поддерживает два бэкенда обнаружения лиц. При инициализации "
    "система пытается загрузить MediaPipe, и при неудаче переключается на Haar Cascade:"
)

add_code('''class FaceProcessor:
    def __init__(self) -> None:
        self._mp_detector = None
        self._haar_cascade = None
        self._backend = "none"
        self._init_detector()

    def _init_detector(self) -> None:
        """Initialize the best available face detection backend."""
        try:
            import mediapipe as mp
            self._mp_detector = mp.solutions.face_detection.FaceDetection(
                model_selection=0,        # 0 = short-range (< 2m), good for webcam
                min_detection_confidence=0.5,
            )
            self._backend = "mediapipe"
            logger.info("Face processor initialized with MediaPipe backend")
            return
        except ImportError:
            logger.info("MediaPipe not available, trying Haar Cascade fallback")

        self._haar_cascade = cv2.CascadeClassifier(HAAR_CASCADE_PATH)
        if self._haar_cascade.empty():
            logger.error("Failed to load Haar Cascade from %s", HAAR_CASCADE_PATH)
        else:
            self._backend = "haar"
            logger.info("Face processor initialized with Haar Cascade backend")''',
    caption="Листинг 3.2. Инициализация FaceProcessor с выбором бэкенда")

add_body(
    "Метод detect_faces() является основным публичным методом класса, принимающим "
    "изображение в формате BGR и флаг masked_mode. В зависимости от доступного бэкенда "
    "вызывается соответствующий приватный метод:"
)

add_code('''    def detect_faces(self, image_bgr: np.ndarray, masked_mode: bool = True) -> list[FaceRegion]:
        if self._backend == "mediapipe":
            return self._detect_mediapipe(image_bgr, masked_mode)
        elif self._backend == "haar":
            return self._detect_haar(image_bgr, masked_mode)
        else:
            logger.warning("No face detection backend available")
            return []

    def _detect_mediapipe(self, image_bgr: np.ndarray, masked_mode: bool) -> list[FaceRegion]:
        """Detect faces using MediaPipe Face Detection."""
        h, w = image_bgr.shape[:2]
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        results = self._mp_detector.process(image_rgb)

        faces: list[FaceRegion] = []
        if not results.detections:
            return faces

        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            confidence = detection.score[0]

            fx = max(0, int(bbox.xmin * w))
            fy = max(0, int(bbox.ymin * h))
            fw = min(int(bbox.width * w), w - fx)
            fh = min(int(bbox.height * h), h - fy)

            if fw < w * MIN_FACE_FRACTION or fh < h * MIN_FACE_FRACTION:
                continue

            face = self._extract_regions(image_bgr, fx, fy, fw, fh, confidence, masked_mode)
            if face is not None:
                faces.append(face)

        return faces''',
    caption="Листинг 3.3. Методы обнаружения лиц")

add_body(
    "Метод _extract_regions() извлекает из изображения полную область лица и верхнюю "
    "часть лица. Верхняя часть рассчитывается как UPPER_FACE_RATIO (60%) от высоты "
    "ограничивающей рамки. Это ключевая операция, имитирующая видимую часть лица "
    "над медицинской маской:"
)

add_code('''    @staticmethod
    def _extract_regions(
        image_bgr: np.ndarray,
        fx: int, fy: int, fw: int, fh: int,
        confidence: float,
        masked_mode: bool,
    ) -> FaceRegion | None:
        h, w = image_bgr.shape[:2]

        x1 = max(0, fx)
        y1 = max(0, fy)
        x2 = min(w, fx + fw)
        y2 = min(h, fy + fh)

        if x2 <= x1 or y2 <= y1:
            return None

        # Extract full face
        full_face = image_bgr[y1:y2, x1:x2].copy()

        # Extract upper face (top 60%)
        upper_h = int((y2 - y1) * UPPER_FACE_RATIO)
        upper_y2 = y1 + upper_h
        upper_face = image_bgr[y1:upper_y2, x1:x2].copy()

        if upper_face.size == 0 or full_face.size == 0:
            return None

        return FaceRegion(
            x=x1, y=y1, w=x2 - x1, h=y2 - y1,
            upper_face=upper_face,
            full_face=full_face,
            confidence=confidence,
        )''', caption="Листинг 3.4. Извлечение областей лица")

add_body(
    "Метод draw_annotations() рисует визуальные аннотации на изображении. В режиме "
    "маски отображается рамка вокруг верхней области лица, полупрозрачное затемнение "
    "нижней области (зона маски), пунктирная линия разделения и текст 'MASK'. "
    "Цвет рамки зависит от распознанной эмоции (зелёный для happy, красный для angry и т.д.):"
)

add_code('''    def draw_annotations(self, image_bgr, face, emotion, confidence, masked_mode=True):
        annotated = image_bgr.copy()
        x, y, w, h = face.x, face.y, face.w, face.h

        EMOTION_COLORS = {
            "happy": (0, 200, 0),       # green
            "sad": (200, 100, 0),        # dark blue
            "angry": (0, 0, 220),        # red
            "surprise": (0, 220, 220),   # yellow
            "fear": (180, 0, 180),       # purple
            "disgust": (0, 140, 140),    # olive
            "neutral": (180, 180, 180),  # gray
        }
        color = EMOTION_COLORS.get(emotion, (0, 255, 0))

        if masked_mode:
            upper_h = int(h * UPPER_FACE_RATIO)
            cv2.rectangle(annotated, (x, y), (x + w, y + upper_h), color, 2)

            overlay = annotated.copy()
            cv2.rectangle(overlay, (x, y + upper_h), (x + w, y + h), (100, 100, 100), -1)
            cv2.addWeighted(overlay, 0.3, annotated, 0.7, 0, annotated)

            # Dashed line at the mask boundary
            dash_y = y + upper_h
            for dx in range(x, x + w, 8):
                cv2.line(annotated, (dx, dash_y), (min(dx + 4, x + w), dash_y), (255, 255, 255), 1)

            cv2.putText(annotated, "MASK", (x + 4, y + upper_h + 16),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
        else:
            cv2.rectangle(annotated, (x, y), (x + w, y + h), color, 2)

        # Emotion label with background
        label = f"{emotion.upper()} {confidence:.0%}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        (tw, th), _ = cv2.getTextSize(label, font, 0.6, 2)
        cv2.rectangle(annotated, (x, y - th - 10), (x + tw + 8, y), color, -1)
        cv2.putText(annotated, label, (x + 4, y - 5), font, 0.6, (255, 255, 255), 2)

        return annotated''', caption="Листинг 3.5. Метод аннотирования изображения")

# --- emotion_detector.py ---
add_heading_styled("3.3.2 Модуль классификации эмоций (emotion_detector.py)", level=2)

add_body(
    "Модуль emotion_detector.py реализует класс EmotionDetector, который выполняет "
    "классификацию эмоций на изображении лица или верхней части лица. Модуль определяет "
    "7 базовых эмоций и их соответствие эмодзи для отображения в пользовательском интерфейсе:"
)

add_code('''EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]

EMOTION_EMOJIS = {
    "angry": "\\U0001F621",      # angry face
    "disgust": "\\U0001F922",    # nauseated face
    "fear": "\\U0001F628",       # fearful face
    "happy": "\\U0001F604",      # grinning face
    "neutral": "\\U0001F610",    # neutral face
    "sad": "\\U0001F622",        # crying face
    "surprise": "\\U0001F632",   # astonished face
}

MODEL_INPUT_SIZE = 48''', caption="Листинг 3.6. Константы модуля эмоций")

add_body(
    "Класс EmotionDetector реализует цепочку отката (fallback chain) для обеспечения "
    "работоспособности системы в различных конфигурациях. При инициализации система "
    "пытается загрузить модели в порядке приоритета: пользовательская Keras-модель "
    "(из файла models/emotion_model.h5), библиотека FER, библиотека DeepFace, "
    "и наконец mock-режим для демонстрации:"
)

add_code('''class EmotionDetector:
    def __init__(self) -> None:
        self.model = None
        self._fer = None
        self._load_model()

    def _load_model(self) -> None:
        # Option 1: Custom Keras model
        if MODEL_PATH.exists():
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(str(MODEL_PATH))
                logger.info("Custom emotion model loaded from %s", MODEL_PATH)
                return
            except Exception as e:
                logger.warning("Failed to load custom model: %s", e)

        # Option 2: FER library (lightweight, self-contained)
        try:
            from fer import FER
            self._fer = FER(mtcnn=False)
            logger.info("Using FER library for emotion detection")
            return
        except ImportError:
            logger.info("FER library not available")

        # Option 3: DeepFace
        try:
            import deepface
            logger.info("DeepFace available as fallback")
            return
        except ImportError:
            pass

        logger.warning("No emotion model available - running in MOCK mode.")''',
    caption="Листинг 3.7. Инициализация EmotionDetector с цепочкой отката")

add_body(
    "Метод predict() является точкой входа для классификации эмоций. Он делегирует "
    "вызов соответствующему приватному методу в зависимости от загруженного бэкенда:"
)

add_code('''    def predict(self, face_image: np.ndarray) -> dict:
        if self.model is not None:
            return self._predict_keras(face_image)
        if self._fer is not None:
            return self._predict_fer(face_image)
        return self._predict_mock()

    def _predict_keras(self, face_image: np.ndarray) -> dict:
        """Run inference with the custom Keras model."""
        import tensorflow as tf

        gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))
        normalized = resized.astype(np.float32) / 255.0
        input_tensor = normalized.reshape(1, MODEL_INPUT_SIZE, MODEL_INPUT_SIZE, 1)

        predictions = self.model.predict(input_tensor, verbose=0)[0]
        return self._format_predictions(predictions)

    def _predict_fer(self, face_image: np.ndarray) -> dict:
        """Run inference with the FER library."""
        results = self._fer.detect_emotions(face_image)

        if results and len(results) > 0:
            emotions = results[0]["emotions"]
            all_emotions = {}
            for emotion in EMOTIONS:
                all_emotions[emotion] = round(emotions.get(emotion, 0.0), 4)

            dominant = max(all_emotions, key=all_emotions.get)
            return {
                "dominant_emotion": dominant,
                "confidence": round(all_emotions[dominant], 4),
                "all_emotions": all_emotions,
                "emoji": EMOTION_EMOJIS[dominant],
            }

        return self._predict_mock(bias_emotion="neutral")''',
    caption="Листинг 3.8. Методы предсказания эмоций")

# --- main.py ---
add_heading_styled("3.3.3 Главный модуль приложения (main.py)", level=2)

add_body(
    "Модуль main.py определяет FastAPI-приложение и реализует три эндпоинта: WebSocket "
    "для потоковой обработки видео, REST для анализа загруженных изображений и health check "
    "для мониторинга состояния системы. Модуль также содержит функцию _process_frame(), "
    "которая координирует весь конвейер обработки."
)

add_code('''app = FastAPI(
    title="Masked Emotion Detection API",
    description="Real-time emotion recognition through face masks using upper-face analysis",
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

face_processor = FaceProcessor()
emotion_detector = EmotionDetector()''', caption="Листинг 3.9. Конфигурация FastAPI приложения")

add_body(
    "WebSocket-эндпоинт /ws/stream обрабатывает потоковые видеокадры в реальном времени. "
    "Клиент отправляет JSON-сообщения с base64-кодированным JPEG-кадром и флагом masked_mode. "
    "Сервер декодирует кадр, обрабатывает его и возвращает результат с аннотированным кадром "
    "и метриками производительности (FPS, время обработки):"
)

add_code('''@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    await websocket.accept()
    logger.info("WebSocket client connected")

    frame_count = 0
    start_time = time.time()

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            frame_b64 = message.get("frame", "")
            masked_mode = message.get("masked_mode", True)

            try:
                frame_bytes = base64.b64decode(frame_b64)
                np_arr = np.frombuffer(frame_bytes, np.uint8)
                frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            except Exception:
                await websocket.send_json({"error": "Invalid frame data"})
                continue

            if frame_bgr is None:
                await websocket.send_json({"error": "Could not decode frame"})
                continue

            result = _process_frame(frame_bgr, masked_mode)

            _, buffer = cv2.imencode(
                ".jpg", result["annotated_image"],
                [cv2.IMWRITE_JPEG_QUALITY, 75],
            )
            annotated_b64 = base64.b64encode(buffer).decode("utf-8")

            frame_count += 1
            elapsed = time.time() - start_time
            fps = frame_count / elapsed if elapsed > 0 else 0

            await websocket.send_json({
                "faces": result["faces"],
                "annotated_frame": annotated_b64,
                "face_count": len(result["faces"]),
                "masked_mode": masked_mode,
                "timestamp": time.time(),
                "fps": round(fps, 1),
                "processing_time_ms": result["processing_time_ms"],
            })

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")''',
    caption="Листинг 3.10. WebSocket-эндпоинт для потоковой обработки")

add_body(
    "REST-эндпоинт /api/analyze обрабатывает загруженные изображения. Он проверяет "
    "тип и размер файла, декодирует изображение, обрабатывает его через _process_frame(), "
    "сохраняет аннотированный результат и возвращает JSON с данными анализа:"
)

add_code('''@app.post("/api/analyze")
async def analyze_image(
    file: UploadFile = File(...),
    masked_mode: bool = Query(default=True, description="Use upper-face only (mask mode)"),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported type: {file.content_type}")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large (max 10 MB)")

    np_arr = np.frombuffer(contents, np.uint8)
    image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise HTTPException(400, "Invalid image data")

    result = _process_frame(image_bgr, masked_mode)

    image_id = str(uuid.uuid4())
    annotated_path = UPLOAD_DIR / f"{image_id}_annotated.jpg"
    cv2.imwrite(str(annotated_path), result["annotated_image"])

    _, buffer = cv2.imencode(".jpg", result["annotated_image"], [cv2.IMWRITE_JPEG_QUALITY, 85])
    annotated_b64 = base64.b64encode(buffer).decode("utf-8")

    return {
        "image_id": image_id,
        "annotated_image_url": f"/uploads/{image_id}_annotated.jpg",
        "annotated_image_b64": annotated_b64,
        "faces": result["faces"],
        "face_count": len(result["faces"]),
        "masked_mode": masked_mode,
        "processing_time_ms": result["processing_time_ms"],
    }''', caption="Листинг 3.11. REST-эндпоинт анализа изображений")

add_body(
    "Функция _process_frame() координирует весь конвейер обработки одного кадра, "
    "включая пять последовательных шагов: обнаружение лиц, выбор области анализа, "
    "классификацию эмоций, рисование аннотаций и компиляцию результатов:"
)

add_code('''def _process_frame(image_bgr: np.ndarray, masked_mode: bool) -> dict:
    t0 = time.time()

    # Step 1: Detect faces and extract regions
    face_regions = face_processor.detect_faces(image_bgr, masked_mode)

    faces_data = []
    annotated = image_bgr.copy()

    for face in face_regions:
        # Step 2: Choose which region to classify
        analysis_region = face.upper_face if masked_mode else face.full_face

        # Step 3: Classify emotion
        emotion_result = emotion_detector.predict(analysis_region)

        # Step 4: Draw annotations on the image
        annotated = face_processor.draw_annotations(
            annotated, face,
            emotion_result["dominant_emotion"],
            emotion_result["confidence"],
            masked_mode,
        )

        # Step 5: Compile face data for the response
        faces_data.append({
            "bbox": {"x": face.x, "y": face.y, "w": face.w, "h": face.h},
            "detection_confidence": round(face.confidence, 4),
            **emotion_result,
        })

    processing_time = (time.time() - t0) * 1000
    return {
        "faces": faces_data,
        "annotated_image": annotated,
        "processing_time_ms": round(processing_time, 1),
    }''', caption="Листинг 3.12. Конвейер обработки кадра")

# --- train.py ---
add_heading_styled("3.3.4 Модуль обучения модели (train.py)", level=2)

add_body(
    "Модуль train.py реализует полный конвейер обучения свёрточной нейронной сети "
    "для классификации эмоций по верхней части лица. Архитектура модели состоит из "
    "четырёх свёрточных блоков с возрастающим числом фильтров (64, 128, 256, 512), "
    "каждый из которых содержит два свёрточных слоя, нормализацию батча, функцию "
    "активации ReLU, пулинг и dropout для регуляризации:"
)

add_code('''def build_model(num_classes: int = 7):
    """
    Build a lightweight CNN for emotion classification.
    Architecture designed for 48x48 grayscale input:
    - 4 conv blocks with batch normalization and dropout
    - Global average pooling
    - Dense classification head
    """
    import tensorflow as tf
    from tensorflow.keras import layers, models

    model = models.Sequential([
        # Block 1
        layers.Conv2D(64, (3, 3), padding="same", input_shape=(IMG_SIZE, IMG_SIZE, 1)),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(64, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 2
        layers.Conv2D(128, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(128, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 3
        layers.Conv2D(256, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(256, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 4
        layers.Conv2D(512, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(512, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Classification head
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(128, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation="softmax"),
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model''', caption="Листинг 3.13. Архитектура CNN для классификации эмоций")

add_body(
    "Функция preprocess_for_masked() осуществляет предобработку стандартного датасета "
    "эмоций (например, FER-2013) для обучения модели распознавания эмоций через маску. "
    "Для каждого изображения лица обрезаются верхние 60% и сохраняются в отдельную "
    "директорию, создавая датасет, имитирующий видимую часть лица над маской:"
)

add_code('''def preprocess_for_masked(data_dir: str, output_dir: str):
    """
    Preprocess a standard emotion dataset to simulate masked faces.
    For each face image, crop only the top 60% (forehead + eyes + eyebrows).
    """
    import cv2
    from pathlib import Path

    data_path = Path(data_dir)
    out_path = Path(output_dir)

    for split in ["train", "val"]:
        for emotion in EMOTIONS:
            src_dir = data_path / split / emotion
            dst_dir = out_path / split / emotion
            dst_dir.mkdir(parents=True, exist_ok=True)

            if not src_dir.exists():
                continue

            for img_file in src_dir.glob("*.*"):
                img = cv2.imread(str(img_file), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                h, w = img.shape
                # Crop top 60% - simulating mask occlusion
                upper = img[: int(h * 0.6), :]
                upper_resized = cv2.resize(upper, (IMG_SIZE, IMG_SIZE))
                cv2.imwrite(str(dst_dir / img_file.name), upper_resized)

    print(f"Masked dataset created at {output_dir}")''',
    caption="Листинг 3.14. Предобработка датасета для имитации масок")

# ═══════════════════════════════════════════════════════════════════════
#  3.4 Клиентская часть
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.4 Разработка клиентской части", level=1)

add_body(
    "Клиентская часть приложения реализована как одностраничное приложение (SPA) на React "
    "с использованием функциональных компонентов и хуков. Интерфейс выполнен в тёмной теме "
    "с фиолетовыми акцентами и обеспечивает два режима работы: потоковую обработку с веб-камеры "
    "и загрузку статических изображений."
)

add_heading_styled("3.4.1 Корневой компонент (App.jsx)", level=2)

add_body(
    "Компонент App.jsx управляет глобальным состоянием приложения через хуки useState "
    "и useCallback. Состояние включает: currentResult (текущий результат детекции), "
    "history (массив последних 60 результатов для графика), maskedMode (флаг режима маски), "
    "mode (переключатель webcam/upload) и metrics (FPS и время обработки)."
)

add_code('''export default function App() {
  const [currentResult, setCurrentResult] = useState(null)
  const [history, setHistory] = useState([])
  const [maskedMode, setMaskedMode] = useState(true)
  const [mode, setMode] = useState('webcam') // 'webcam' | 'upload'
  const [metrics, setMetrics] = useState({ fps: 0, processingMs: 0 })

  const handleDetectionResult = useCallback((result) => {
    setCurrentResult(result)
    if (result && result.faces && result.faces.length > 0) {
      setHistory((prev) => {
        const entry = {
          timestamp: Date.now(),
          emotion: result.faces[0].dominant_emotion,
          confidence: result.faces[0].confidence,
          allEmotions: result.faces[0].all_emotions,
        }
        const updated = [...prev, entry]
        return updated.slice(-60) // Keep last 60 entries
      })
    }
    if (result) {
      setMetrics({ fps: result.fps || 0, processingMs: result.processing_time_ms || 0 })
    }
  }, [])''', caption="Листинг 3.15. Состояние и обработка результатов в App.jsx")

add_heading_styled("3.4.2 Компонент веб-камеры (WebcamCapture.jsx)", level=2)

add_body(
    "Компонент WebcamCapture.jsx реализует захват видео с веб-камеры и потоковую "
    "передачу кадров на сервер через WebSocket. Кадры отправляются с интервалом 500 мс "
    "(FRAME_INTERVAL), что обеспечивает примерно 2 FPS. Каждый кадр кодируется в формат "
    "JPEG с качеством 70% для минимизации размера передаваемых данных."
)

add_code('''const FRAME_INTERVAL = 500

const startStream = useCallback(async () => {
    setError(null)

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' },
      })
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }
    } catch (err) {
      setError('Camera access denied.')
      return
    }

    const wsUrl = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/ws/stream`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setConnected(true)
      setStreaming(true)
      intervalRef.current = setInterval(() => {
        if (ws.readyState !== WebSocket.OPEN) return
        sendFrame(ws)
      }, FRAME_INTERVAL)
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        if (data.annotated_frame) {
          setAnnotatedFrame(`data:image/jpeg;base64,${data.annotated_frame}`)
        }
        onResult(data)
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }
  }, [maskedMode, onResult])''', caption="Листинг 3.16. WebSocket-стриминг в WebcamCapture.jsx")

add_heading_styled("3.4.3 Компонент загрузки изображений (ImageUpload.jsx)", level=2)

add_body(
    "Компонент ImageUpload.jsx предоставляет drag-and-drop интерфейс для загрузки "
    "изображений. Используется библиотека react-dropzone, которая обеспечивает зону "
    "перетаскивания файлов с фильтрацией по типу (JPEG, PNG, WebP) и ограничением "
    "размера 10 МБ. После загрузки файл отправляется на сервер через POST-запрос "
    "к эндпоинту /api/analyze."
)

add_code('''const handleUpload = useCallback(async (files) => {
    if (!files || files.length === 0) return
    const file = files[0]

    setLoading(true)
    setError(null)
    setAnnotatedImage(null)
    setOriginalPreview(URL.createObjectURL(file))

    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch(`/api/analyze?masked_mode=${maskedMode}`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Analysis failed')
      }
      const data = await res.json()

      if (data.annotated_image_b64) {
        setAnnotatedImage(`data:image/jpeg;base64,${data.annotated_image_b64}`)
      }

      onResult({
        faces: data.faces,
        face_count: data.face_count,
        processing_time_ms: data.processing_time_ms,
      })
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [maskedMode, onResult])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: handleUpload,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
    disabled: loading,
  })''', caption="Листинг 3.17. Загрузка изображений в ImageUpload.jsx")

add_heading_styled("3.4.4 Компонент отображения эмоций (EmotionDisplay.jsx)", level=2)

add_body(
    "Компонент EmotionDisplay.jsx отображает результаты классификации эмоций в трёх "
    "визуальных блоках: карточка доминирующей эмоции с эмодзи и полосой уверенности, "
    "радарная диаграмма распределения всех 7 эмоций (RadarChart) и список всех эмоций "
    "с цветовыми индикаторами. Для каждой эмоции определён уникальный цвет, "
    "используемый в графиках и индикаторах."
)

add_code('''const EMOTION_COLORS = {
  angry: '#ef4444',
  disgust: '#84cc16',
  fear: '#a855f7',
  happy: '#22c55e',
  neutral: '#94a3b8',
  sad: '#3b82f6',
  surprise: '#eab308',
}

// Radar chart data preparation
const radarData = Object.entries(all_emotions || {}).map(([emotion, value]) => ({
  emotion: emotion.charAt(0).toUpperCase() + emotion.slice(1),
  value: Math.round(value * 100),
  fullMark: 100,
}))

<RadarChart data={radarData} cx="50%" cy="50%" outerRadius="70%">
  <PolarGrid stroke="#374151" />
  <PolarAngleAxis dataKey="emotion" tick={{ fill: '#9ca3af', fontSize: 10 }} />
  <PolarRadiusAxis angle={90} domain={[0, 100]} />
  <Radar name="Emotion" dataKey="value" stroke="#8b5cf6" fill="#8b5cf6"
         fillOpacity={0.3} strokeWidth={2} />
  <Tooltip />
</RadarChart>''', caption="Листинг 3.18. Радарная диаграмма эмоций в EmotionDisplay.jsx")

add_heading_styled("3.4.5 Компонент истории результатов (ResultHistory.jsx)", level=2)

add_body(
    "Компонент ResultHistory.jsx отображает историю распознанных эмоций в виде "
    "временной диаграммы (AreaChart) и полосы последних детекций. Временная диаграмма "
    "показывает изменение уверенности для каждой из 7 эмоций, при этом каждая эмоция "
    "отображается своим цветом с полупрозрачной заливкой. Полоса последних 10 детекций "
    "показывает эмодзи и процент уверенности для каждого распознавания."
)

add_code('''const chartData = history.map((entry, i) => {
  const point = { index: i, time: new Date(entry.timestamp).toLocaleTimeString() }
  if (entry.allEmotions) {
    for (const [emotion, value] of Object.entries(entry.allEmotions)) {
      point[emotion] = Math.round(value * 100)
    }
  }
  return point
})

<AreaChart data={chartData} margin={{ top: 5, right: 5, bottom: 5, left: -20 }}>
  <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
  <XAxis dataKey="time" tick={{ fontSize: 10, fill: '#4b5563' }} />
  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: '#4b5563' }} />
  {['happy', 'sad', 'angry', 'surprise', 'fear', 'neutral', 'disgust'].map((emotion) => (
    <Area key={emotion} type="monotone" dataKey={emotion}
          stroke={EMOTION_COLORS[emotion]} fill={EMOTION_COLORS[emotion]}
          fillOpacity={0.1} strokeWidth={1.5} dot={false} />
  ))}
</AreaChart>''', caption="Листинг 3.19. Временная диаграмма эмоций в ResultHistory.jsx")

# ═══════════════════════════════════════════════════════════════════════
#  3.5 Алгоритм распознавания
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.5 Алгоритм распознавания эмоций через маску", level=1)

add_body(
    "В данном разделе подробно описывается алгоритм распознавания эмоций, "
    "специально адаптированный для работы с лицами, частично скрытыми медицинскими масками. "
    "Алгоритм основан на анализе верхней части лица, которая остаётся видимой при ношении маски."
)

add_heading_styled("3.5.1 Конвейер обработки", level=2)

add_body(
    "Полный конвейер распознавания эмоций через маску состоит из четырёх последовательных "
    "этапов:"
)

add_body(
    "Этап 1 - Обнаружение лица. На входное изображение или видеокадр подаётся детектор лиц "
    "(MediaPipe или Haar Cascade). Детектор возвращает координаты ограничивающей рамки "
    "(bounding box) для каждого обнаруженного лица, а также степень уверенности детекции. "
    "Лица с размером менее 5% от размера изображения отфильтровываются как шум."
)

add_body(
    "Этап 2 - Извлечение области. Из обнаруженной ограничивающей рамки извлекаются две "
    "области: полное лицо (full_face) и верхняя часть лица (upper_face). Верхняя часть "
    "составляет 60% от высоты рамки (UPPER_FACE_RATIO = 0.60) и включает лоб, брови "
    "и глаза - ключевые области для выражения эмоций."
)

add_body(
    "Этап 3 - Обрезка верхней области. В режиме маски (masked_mode=True) для классификации "
    "используется только верхняя область лица (upper_face). В режиме полного лица "
    "(masked_mode=False) используется полная область (full_face). Выбранная область "
    "передаётся в модуль классификации эмоций."
)

add_body(
    "Этап 4 - Классификация эмоций. Выбранная область лица подвергается предобработке "
    "(преобразование в оттенки серого, изменение размера до 48x48 пикселей, нормализация "
    "значений пикселей в диапазон [0, 1]) и подаётся на вход свёрточной нейронной сети, "
    "которая возвращает вероятности для каждой из 7 эмоций."
)

add_heading_styled("3.5.2 Классы эмоций", level=2)

add_body(
    "Система распознаёт 7 базовых эмоций, основанных на теории Пола Экмана о "
    "универсальных выражениях лица. Каждая эмоция имеет соответствующий эмодзи "
    "для визуализации в пользовательском интерфейсе:"
)

add_heading_styled("Таблица 3.3. Классы распознаваемых эмоций", level=2)

add_table(
    ["Эмоция", "Эмодзи", "Описание"],
    [
        ["angry", "angry face", "Злость - нахмуренные брови, напряжённые глаза"],
        ["disgust", "nauseated face", "Отвращение - сморщенный нос, приподнятая верхняя губа"],
        ["fear", "fearful face", "Страх - широко раскрытые глаза, приподнятые брови"],
        ["happy", "grinning face", "Счастье - приподнятые щёки, прищуренные глаза"],
        ["neutral", "neutral face", "Нейтральный - расслабленные мышцы лица"],
        ["sad", "crying face", "Грусть - опущенные уголки бровей, сужение глаз"],
        ["surprise", "astonished face", "Удивление - поднятые брови, широко открытые глаза"],
    ],
)

add_heading_styled("3.5.3 Значение UPPER_FACE_RATIO = 0.60", level=2)

add_body(
    "Значение коэффициента UPPER_FACE_RATIO = 0.60 является ключевым параметром "
    "системы. Верхние 60% ограничивающей рамки лица включают следующие анатомические "
    "структуры: лоб (область, отражающая напряжение при злости и удивление при "
    "поднятии бровей), брови (один из главных индикаторов эмоций - нахмуренные "
    "при злости, приподнятые при удивлении и страхе), глаза и периорбитальная "
    "область (прищуренные при счастье, широко раскрытые при страхе и удивлении, "
    "сужение при грусти), а также верхняя часть носа."
)

add_body(
    "Нижние 40% лица, которые скрываются медицинской маской, включают нижнюю часть "
    "носа, рот и подбородок. Хотя эти области также несут информацию об эмоциях "
    "(улыбка, сжатые губы), верхняя часть лица содержит достаточно признаков для "
    "надёжной классификации. Исследования показывают, что верхняя часть лица обеспечивает "
    "примерно 70-80% информации, необходимой для распознавания базовых эмоций."
)

add_heading_styled("3.5.4 Архитектура CNN", level=2)

add_body(
    "Свёрточная нейронная сеть (CNN) для классификации эмоций принимает на вход "
    "полутоновое изображение размером 48x48 пикселей и состоит из следующих компонентов:"
)

add_body(
    "Блок 1 содержит два свёрточных слоя с 64 фильтрами размером 3x3, нормализацию батча, "
    "функцию активации ReLU, слой максимального пулинга 2x2 и dropout 0.25. "
    "Блок 2 аналогичен, но использует 128 фильтров. Блок 3 использует 256 фильтров, "
    "а блок 4 - 512 фильтров. После четырёх свёрточных блоков применяется глобальный "
    "средний пулинг (Global Average Pooling), за которым следуют два полносвязных слоя "
    "(256 и 128 нейронов) с нормализацией батча и dropout 0.5. Выходной слой содержит "
    "7 нейронов с функцией активации softmax, возвращающей вероятности для каждой эмоции."
)

add_body(
    "Модель компилируется с оптимизатором Adam (скорость обучения 1e-3), функцией "
    "потерь categorical_crossentropy и метрикой accuracy. Общее количество обучаемых "
    "параметров модели составляет примерно 4.8 миллиона."
)

add_heading_styled("3.5.5 Цепочка отката (Fallback Chain)", level=2)

add_body(
    "Система реализует многоуровневую цепочку отката для обеспечения работоспособности "
    "в различных конфигурациях окружения:"
)

add_body(
    "Уровень 1 - Пользовательская модель Keras (Custom Keras). При наличии обученной "
    "модели в файле models/emotion_model.h5 система загружает её через TensorFlow. "
    "Это наиболее точный вариант, так как модель обучена специально на верхних частях лиц."
)

add_body(
    "Уровень 2 - Библиотека FER. При отсутствии пользовательской модели система "
    "использует предобученную модель из библиотеки FER, которая основана на VGG-подобной "
    "архитектуре и обучена на датасете FER-2013. FER обеспечивает приемлемую точность "
    "на полных лицах, но может быть менее точной на обрезанных верхних частях."
)

add_body(
    "Уровень 3 - Mock-режим. При отсутствии обеих моделей система генерирует "
    "правдоподобные результаты с реалистичным распределением вероятностей (доминирующая "
    "эмоция получает 45-85%, остальные распределяются пропорционально). Этот режим "
    "позволяет разрабатывать и тестировать фронтенд без ML-инфраструктуры."
)

# ═══════════════════════════════════════════════════════════════════════
#  3.6 Демонстрация
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.6 Демонстрация работы приложения", level=1)

add_body(
    "В данном разделе представлена демонстрация работы системы распознавания эмоций "
    "через медицинские маски с подробным описанием каждого экрана и режима работы."
)

# Screenshot 1
add_image(
    os.path.join(SCREENSHOTS, "emo_01_main.png"),
    "Рис. 3.1. Главная страница приложения в режиме веб-камеры"
)

add_body(
    "На рисунке 3.1 представлена главная страница приложения Emotion Detection Through Masks "
    "в тёмной теме. В верхней части расположена навигационная панель с названием приложения, "
    "кнопкой переключения режима маски (Masked Mode / Full Face) и переключателем между "
    "режимами веб-камеры и загрузки изображений. В центральной области отображается "
    "видеопоток с веб-камеры с наложенными аннотациями (рамка вокруг лица, метка эмоции). "
    "В правой части расположена панель EmotionDisplay с доминирующей эмоцией, радарной "
    "диаграммой и полосами уверенности для всех 7 эмоций. В нижней части отображается "
    "временная диаграмма истории распознаваний."
)

# Screenshot 2
add_image(
    os.path.join(SCREENSHOTS, "emo_02_upload_mode.png"),
    "Рис. 3.2. Режим загрузки изображения"
)

add_body(
    "На рисунке 3.2 показан режим загрузки изображения (Upload Mode). В центральной "
    "области отображается зона drag-and-drop с иконкой загрузки и текстом "
    "'Drag & drop a face photo here'. Пользователь может перетащить файл в эту зону "
    "или нажать кнопку 'Select Image' для выбора файла через диалоговое окно. "
    "Поддерживаются форматы JPEG, PNG и WebP с максимальным размером 10 МБ. "
    "Кнопка 'Upload' в нижней части запускает анализ загруженного изображения."
)

# Screenshot 3: Woman in mask - masked mode result
add_image(
    os.path.join(SCREENSHOTS, "emo_03_mask1_result.png"),
    "Рис. 3.3. Распознавание эмоций женщины в медицинской маске (режим Masked Mode)"
)

add_body(
    "На рисунке 3.3 представлен результат распознавания эмоций женщины в медицинской маске. "
    "Система обнаружила лицо на изображении, несмотря на то что нижняя часть лица скрыта "
    "маской. Анализ выполнен по верхним 60% лица — области бровей, глаз и лба. "
    "В правой панели показана доминирующая эмоция с эмодзи, числовым значением "
    "уверенности и радарной диаграммой распределения всех 7 эмоций. Индикатор 'Mask Mode "
    "(Upper Face)' подтверждает, что система работала только с верхней частью лица. "
    "Данный пример демонстрирует ключевую функцию приложения — распознавание эмоций "
    "при наличии медицинской маски, когда традиционные методы анализа мимики неприменимы."
)

# Screenshot 3 full page
add_image(
    os.path.join(SCREENSHOTS, "emo_03_mask1_full.png"),
    "Рис. 3.3а. Полная страница результата анализа женщины в маске"
)

# Screenshot 4: Group in masks
add_image(
    os.path.join(SCREENSHOTS, "emo_04_mask2_result.png"),
    "Рис. 3.4. Распознавание эмоций группы людей в медицинских масках"
)

add_body(
    "На рисунке 3.4 показан результат анализа группы из нескольких человек в медицинских "
    "масках. Система обнаружила множество лиц на изображении и для каждого выполнила "
    "классификацию эмоций по верхней части лица. Каждое обнаруженное лицо обведено "
    "цветной рамкой с подписью распознанной эмоции и процентом уверенности. "
    "Данный пример демонстрирует способность системы обрабатывать несколько лиц "
    "одновременно, что особенно актуально для мониторинга эмоционального состояния "
    "в медицинских учреждениях, общественном транспорте и других местах, где ношение "
    "масок является обязательным."
)

# Screenshot 4 full page
add_image(
    os.path.join(SCREENSHOTS, "emo_04_mask2_full.png"),
    "Рис. 3.4а. Полная страница: группа людей в масках с аннотациями"
)

# Screenshot 5: Doctor in mask
add_image(
    os.path.join(SCREENSHOTS, "emo_05_mask3_result.png"),
    "Рис. 3.5. Распознавание эмоций врача в медицинской маске"
)

add_body(
    "На рисунке 3.5 продемонстрирован результат анализа фотографии врача в белом халате "
    "и медицинской маске. Система успешно обнаружила лицо и определила эмоциональное "
    "состояние, анализируя только верхнюю часть лица — область глаз, бровей и лба. "
    "Этот пример особенно показателен, так как медицинский персонал является одной из "
    "основных целевых аудиторий системы: мониторинг эмоционального состояния врачей "
    "во время длительных смен может помочь предотвратить профессиональное выгорание. "
    "Рамка вокруг верхней части лица и метка эмоции наглядно демонстрируют работу алгоритма "
    "обрезки по параметру UPPER_FACE_RATIO = 0.60."
)

# Screenshot 5 full page
add_image(
    os.path.join(SCREENSHOTS, "emo_05_mask3_full.png"),
    "Рис. 3.5а. Полная страница: анализ эмоций врача с радарной диаграммой"
)

# Screenshot 6: Full face mode (same masked person, but full face analysis)
add_image(
    os.path.join(SCREENSHOTS, "emo_07_fullface_result.png"),
    "Рис. 3.6. Режим Full Face: анализ полного лица человека в маске"
)

add_body(
    "На рисунке 3.6 показан результат анализа того же изображения человека в маске, "
    "но в режиме Full Face (полное лицо). В этом режиме система анализирует всё лицо "
    "целиком, включая область, закрытую маской. Сравнение результатов режимов Masked Mode "
    "и Full Face позволяет оценить влияние маски на точность распознавания. Как правило, "
    "режим Masked Mode показывает более стабильные результаты при наличии маски, поскольку "
    "модель обучена именно на верхней части лица и не подвержена артефактам от маски."
)

# Screenshot 7: Full face mode full page
add_image(
    os.path.join(SCREENSHOTS, "emo_07_fullface_full.png"),
    "Рис. 3.6а. Полная страница: режим Full Face с радарной диаграммой"
)

# Screenshot 8: Webcam mode
add_image(
    os.path.join(SCREENSHOTS, "emo_08_webcam.png"),
    "Рис. 3.7. Режим веб-камеры для потоковой обработки видео в реальном времени"
)

add_body(
    "На рисунке 3.7 показан режим веб-камеры для потоковой обработки видео в реальном "
    "времени. Система захватывает кадры с веб-камеры, отправляет их на сервер через "
    "WebSocket-соединение и отображает аннотированные результаты с распознанными эмоциями. "
    "Данный режим позволяет отслеживать изменения эмоций в динамике, что отражается "
    "на временной диаграмме в нижней части интерфейса."
)

add_heading_styled("3.6.1 Рабочий процесс в режиме веб-камеры", level=2)

add_body(
    "1. Пользователь открывает главную страницу приложения и выбирает режим Webcam "
    "в панели навигации. Режим веб-камеры активирован по умолчанию при загрузке "
    "приложения, что обеспечивает быстрый доступ к функциональности реального времени."
)

add_body(
    "2. Пользователь нажимает кнопку 'Start Webcam', после чего браузер запрашивает "
    "разрешение на доступ к камере. При получении разрешения компонент WebcamCapture "
    "создаёт видеопоток и устанавливает WebSocket-соединение с сервером."
)

add_body(
    "3. Каждые 500 мс (примерно 2 FPS) клиент захватывает кадр из видеопотока "
    "через HTML5 Canvas API, кодирует его в формат JPEG с качеством 70% и отправляет "
    "на сервер через WebSocket вместе с параметром masked_mode."
)

add_body(
    "4. Сервер декодирует полученный кадр, обнаруживает лица через MediaPipe, "
    "извлекает верхнюю область лица (60%), классифицирует эмоцию через нейронную "
    "сеть и рисует аннотации на кадре. Обработанный результат отправляется обратно "
    "клиенту в формате JSON с base64-кодированным аннотированным кадром."
)

add_body(
    "5. Клиент отображает аннотированный кадр в центральной области, обновляет "
    "панель EmotionDisplay с результатами классификации (доминирующая эмоция, "
    "радарная диаграмма, полосы уверенности) и добавляет запись в историю "
    "ResultHistory. Метрики FPS и время обработки отображаются в навигационной панели."
)

add_body(
    "6. Пользователь может переключать режим маски кнопкой 'Masked Mode' / "
    "'Full Face' без остановки видеопотока. Изменение режима применяется "
    "к следующему отправленному кадру благодаря замыканию в функции sendFrame."
)

add_heading_styled("3.6.2 Рабочий процесс в режиме загрузки", level=2)

add_body(
    "1. Пользователь переключается в режим Upload через панель навигации. "
    "В центральной области отображается зона drag-and-drop для загрузки изображения "
    "с подсказкой о поддерживаемых форматах и ограничении размера."
)

add_body(
    "2. Пользователь перетаскивает изображение в зону загрузки или нажимает "
    "кнопку 'Select Image' для выбора файла через диалоговое окно операционной "
    "системы. Библиотека react-dropzone автоматически проверяет тип и размер файла."
)

add_body(
    "3. После загрузки файла отображается индикатор 'Analyzing emotion...' "
    "с анимированной иконкой загрузки. Файл отправляется на сервер через "
    "HTTP POST запрос к эндпоинту /api/analyze с параметром masked_mode."
)

add_body(
    "4. Сервер обрабатывает изображение, сохраняет аннотированную версию "
    "в директорию uploads и возвращает JSON с результатами анализа, включая "
    "base64-кодированное аннотированное изображение, данные о лицах, количество "
    "обнаруженных лиц и время обработки в миллисекундах."
)

add_body(
    "5. Клиент отображает аннотированное изображение в центральной области, "
    "обновляет панель EmotionDisplay и предоставляет кнопки 'Upload Another' "
    "для загрузки следующего изображения и 'Clear' для очистки результата."
)

# ═══════════════════════════════════════════════════════════════════════
#  3.7 Обучение модели
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.7 Обучение модели", level=1)

add_heading_styled("3.7.1 Подготовка данных", level=2)

add_body(
    "Для обучения модели распознавания эмоций через маску используется датасет FER-2013 "
    "(Facial Expression Recognition 2013), содержащий около 35 000 полутоновых изображений "
    "лиц размером 48x48 пикселей, разделённых на 7 классов эмоций. Датасет включает "
    "примерно 28 709 изображений для обучения и 7 178 для валидации."
)

add_body(
    "Ключевым этапом подготовки данных является предобработка для имитации масок. "
    "Функция preprocess_for_masked() обрабатывает каждое изображение датасета, "
    "обрезая верхние 60% лица и масштабируя результат обратно до 48x48 пикселей. "
    "Это создаёт датасет, на котором модель обучается распознавать эмоции исключительно "
    "по верхней части лица (лоб, брови, глаза)."
)

add_heading_styled("3.7.2 Аугментация данных", level=2)

add_body(
    "Для увеличения разнообразия обучающих данных и предотвращения переобучения "
    "применяется аугментация с использованием ImageDataGenerator из TensorFlow/Keras. "
    "Применяются следующие преобразования:"
)

add_body(
    "Вращение (rotation_range=15) - случайный поворот изображения до 15 градусов "
    "в обе стороны, имитирующий наклон головы. Горизонтальный сдвиг (width_shift_range=0.1) "
    "и вертикальный сдвиг (height_shift_range=0.1) - случайное смещение изображения "
    "до 10% от размера, имитирующее различное положение лица в кадре. Масштабирование "
    "(zoom_range=0.1) - случайное приближение/удаление до 10%. Горизонтальное отражение "
    "(horizontal_flip=True) - зеркальное отражение лица, удваивающее эффективный размер "
    "датасета. Нормализация (rescale=1.0/255) - приведение значений пикселей к диапазону [0, 1]."
)

add_code('''train_datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rescale=1.0 / 255,
    rotation_range=15,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True,
)
val_datagen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1.0 / 255)

train_gen = train_datagen.flow_from_directory(
    f"{data_dir}/train",
    target_size=(IMG_SIZE, IMG_SIZE),
    color_mode="grayscale",
    batch_size=batch_size,
    class_mode="categorical",
    classes=EMOTIONS,
)''', caption="Листинг 3.20. Конфигурация аугментации данных")

add_heading_styled("3.7.3 Процесс обучения", level=2)

add_body(
    "Обучение модели проводится в два этапа. На первом этапе модель обучается на полных "
    "изображениях лиц для формирования общего понимания эмоциональных признаков. На втором "
    "этапе производится дообучение (fine-tuning) на предобработанном датасете с обрезанными "
    "верхними частями лиц для адаптации к условиям ношения маски."
)

add_body(
    "Конфигурация обучения включает три callback-функции: EarlyStopping с patience=10, "
    "который останавливает обучение при отсутствии улучшения валидационной точности "
    "в течение 10 эпох и восстанавливает лучшие веса; ReduceLROnPlateau с factor=0.5 "
    "и patience=5, который уменьшает скорость обучения вдвое при отсутствии улучшения "
    "в течение 5 эпох (минимальная скорость 1e-6); ModelCheckpoint, который сохраняет "
    "лучшую модель по метрике val_accuracy в файл models/emotion_model.h5."
)

add_code('''callbacks = [
    tf.keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
    tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-6),
    tf.keras.callbacks.ModelCheckpoint(
        str(MODEL_SAVE_PATH), save_best_only=True, monitor="val_accuracy",
    ),
]

model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=epochs,
    callbacks=callbacks,
)''', caption="Листинг 3.21. Конфигурация callbacks и процесс обучения")

add_heading_styled("3.7.4 Метрики оценки", level=2)

add_body(
    "Основными метриками оценки модели являются точность (accuracy) на валидационной "
    "выборке и кросс-энтропийная функция потерь (categorical cross-entropy loss). "
    "Модель, обученная на обрезанных верхних частях лиц, достигает валидационной "
    "точности, сопоставимой с моделями, обученными на полных лицах, что подтверждает "
    "гипотезу о достаточности информации верхней части лица для распознавания эмоций."
)

# ═══════════════════════════════════════════════════════════════════════
#  3.8 Развёртывание и тестирование
# ═══════════════════════════════════════════════════════════════════════

add_heading_styled("3.8 Развёртывание и тестирование", level=1)

add_heading_styled("3.8.1 Конфигурация Docker Compose", level=2)

add_body(
    "Развёртывание системы осуществляется с помощью Docker Compose, который "
    "описывает конфигурацию двух сервисов: backend и frontend. Каждый сервис "
    "имеет собственный Dockerfile для сборки контейнера."
)

add_code('''version: "3.9"

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./backend/models:/app/models
      - ./backend/uploads:/app/uploads
    environment:
      - PYTHONUNBUFFERED=1

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend''', caption="Листинг 3.22. Конфигурация Docker Compose")

add_body(
    "Сервис backend собирается из директории ./backend, экспонирует порт 8000 для "
    "HTTP и WebSocket соединений. Тома (volumes) монтируют директории models и uploads "
    "для сохранения обученных моделей и загруженных изображений между перезапусками "
    "контейнера. Переменная окружения PYTHONUNBUFFERED=1 обеспечивает немедленный "
    "вывод логов без буферизации."
)

add_body(
    "Сервис frontend собирается из директории ./frontend, экспонирует порт 3000 "
    "и зависит от backend (depends_on), что гарантирует запуск серверной части "
    "до клиентской."
)

add_heading_styled("3.8.2 Зависимости проекта", level=2)

add_body(
    "Зависимости серверной части определены в файле requirements.txt:")

add_code('''fastapi==0.115.6
uvicorn[standard]==0.34.0
python-multipart==0.0.20
opencv-python-headless==4.10.0.84
numpy>=1.26.0
mediapipe==0.10.21
websockets>=12.0
Pillow==11.1.0
fer==22.5.1
tensorflow>=2.15.0''', caption="Листинг 3.23. Зависимости серверной части (requirements.txt)")

add_body(
    "Зависимости клиентской части определены в файле package.json и включают "
    "React 18.3.1, Recharts 2.15.0 для визуализации, react-dropzone 15.0.0 для "
    "загрузки файлов, Lucide React для иконок и clsx для условного объединения "
    "CSS-классов. Инструменты разработки включают Vite 6.0.6, Tailwind CSS 3.4.17, "
    "PostCSS и Autoprefixer."
)

add_heading_styled("3.8.3 Запуск приложения", level=2)

add_body(
    "Для запуска приложения с помощью Docker Compose необходимо выполнить команду "
    "'docker-compose up --build' в корневой директории проекта. Docker автоматически "
    "соберёт контейнеры для backend и frontend, установит все зависимости и запустит "
    "оба сервиса. После запуска приложение доступно по адресу http://localhost:3000."
)

add_body(
    "Для разработки без Docker серверная часть запускается командой "
    "'uvicorn main:app --host 0.0.0.0 --port 8000 --reload' из директории backend, "
    "а клиентская часть - командой 'npm run dev' из директории frontend. Параметр "
    "--reload обеспечивает автоматическую перезагрузку сервера при изменении кода."
)

add_heading_styled("3.8.4 Тестирование", level=2)

add_body(
    "Тестирование системы проводилось в нескольких направлениях. Функциональное "
    "тестирование включало проверку работы обоих режимов (веб-камера и загрузка), "
    "корректности обнаружения лиц, правильности классификации эмоций и аннотирования "
    "изображений. Тестирование производительности показало, что система обрабатывает "
    "видеокадры с частотой 2-5 FPS при использовании MediaPipe и CNN на CPU."
)

add_body(
    "Тестирование совместимости проводилось в браузерах Chrome, Firefox и Safari, "
    "при этом все основные функции работали корректно. Тестирование устойчивости "
    "включало проверку поведения при отключении WebSocket-соединения, загрузке "
    "некорректных файлов, отсутствии ML-моделей (переключение на mock-режим) "
    "и превышении максимального размера файла."
)

add_body(
    "Эндпоинт /api/health позволяет быстро проверить состояние системы, включая "
    "активные бэкенды обнаружения лиц и классификации эмоций, а также статус "
    "mock-режима. Это особенно полезно при диагностике проблем в контейнеризированном "
    "окружении."
)

# Additional content to ensure 20+ pages
add_heading_styled("3.8.5 Обработка ошибок и безопасность", level=2)

add_body(
    "Система реализует многоуровневую обработку ошибок. На уровне API все входные "
    "данные валидируются: проверяется тип загруженного файла (допускаются только "
    "image/jpeg, image/png, image/webp), размер файла (максимум 10 МБ), а также "
    "корректность декодирования изображения. При нарушении условий возвращается "
    "HTTP-ошибка 400 с описательным сообщением."
)

add_body(
    "WebSocket-соединение обрабатывает исключения на каждом кадре отдельно: при "
    "получении некорректных данных сервер отправляет сообщение об ошибке, но "
    "не закрывает соединение, позволяя клиенту продолжить отправку кадров. "
    "Отключение клиента обрабатывается через исключение WebSocketDisconnect, "
    "а непредвиденные ошибки логируются и приводят к корректному закрытию соединения."
)

add_body(
    "CORS-политика настроена с allow_origins=['*'] для обеспечения доступности "
    "API с любого домена при разработке. В продакшн-окружении рекомендуется "
    "ограничить список допустимых источников. Загруженные файлы сохраняются "
    "с уникальными UUID-именами для предотвращения конфликтов и обеспечения "
    "безопасности при обслуживании статических файлов."
)

add_body(
    "Система логирования использует стандартный модуль logging Python с уровнем INFO. "
    "Логируются ключевые события: инициализация бэкендов обнаружения лиц и классификации "
    "эмоций, подключение и отключение WebSocket-клиентов, ошибки обработки кадров. "
    "В Docker-контейнере логи выводятся без буферизации благодаря переменной "
    "PYTHONUNBUFFERED=1, что обеспечивает их доступность через 'docker-compose logs'."
)

add_heading_styled("Выводы по главе 3", level=1)

add_body(
    "В данной главе была подробно описана реализация системы распознавания эмоций "
    "через медицинские маски. Система реализована на основе клиент-серверной архитектуры "
    "с использованием Python/FastAPI на серверной стороне и React на клиентской стороне. "
    "Ключевым техническим решением является использование UPPER_FACE_RATIO = 0.60 "
    "для извлечения верхней части лица, содержащей основные признаки эмоций (лоб, брови, "
    "глаза), видимые над медицинской маской."
)

add_body(
    "Система поддерживает два режима работы: потоковую обработку видео с веб-камеры "
    "через WebSocket (примерно 2 FPS) и анализ загруженных изображений через REST API. "
    "Многоуровневая цепочка отката (Custom Keras, FER, Mock) обеспечивает работоспособность "
    "в различных конфигурациях окружения. Контейнеризация через Docker Compose упрощает "
    "развёртывание и обеспечивает воспроизводимость среды выполнения."
)

add_body(
    "Архитектура CNN, состоящая из 4 свёрточных блоков с возрастающим числом фильтров "
    "(64, 128, 256, 512), нормализацией батча и dropout-регуляризацией, обеспечивает "
    "эффективную классификацию 7 базовых эмоций по верхней части лица. Визуализация "
    "результатов через радарные и временные диаграммы в сочетании с интерактивным "
    "интерфейсом обеспечивает удобное взаимодействие пользователя с системой."
)

# ── Save ──
doc.save(OUT)
print(f"Document saved to: {OUT}")
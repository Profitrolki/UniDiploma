"""
Generate Word document for Diploma Thesis Chapter 3 - Emotion Mask Detector.
"""

from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_PATH = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma/emotion-mask-detector/Глава_3_Реализация.docx"

IMAGE_1 = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma/emotion-mask-detector/backend/uploads/93682d9c-114d-4ffd-8d2f-7c53bde957cb_annotated.jpg"
IMAGE_2 = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma/emotion-mask-detector/backend/uploads/ffbcc287-9911-451a-a7b2-14a561f31c3a_annotated.jpg"

# ── Code snippets from actual source files ──

WEBSOCKET_CODE = r'''@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """
    Real-time emotion detection over WebSocket.

    Protocol:
    - Client sends JSON: {"frame": "<base64 JPEG>", "masked_mode": true/false}
    - Server responds JSON: {
        "faces": [...],
        "annotated_frame": "<base64 JPEG>",
        "timestamp": float,
        "fps": float
      }
    """
    await websocket.accept()
    logger.info("WebSocket client connected")

    frame_count = 0
    start_time = time.time()

    try:
        while True:
            # Receive frame from client
            data = await websocket.receive_text()
            message = json.loads(data)

            frame_b64 = message.get("frame", "")
            masked_mode = message.get("masked_mode", True)

            # Decode the base64 JPEG frame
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

            # Process the frame
            result = _process_frame(frame_bgr, masked_mode)

            # Encode annotated frame back to base64 JPEG
            _, buffer = cv2.imencode(
                ".jpg", result["annotated_image"],
                [cv2.IMWRITE_JPEG_QUALITY, 75],
            )
            annotated_b64 = base64.b64encode(buffer).decode("utf-8")

            # Calculate FPS
            frame_count += 1
            elapsed = time.time() - start_time
            fps = frame_count / elapsed if elapsed > 0 else 0

            # Send result back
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
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error("WebSocket error: %s", e)
'''

DETECT_FACES_CODE = r'''def detect_faces(self, image_bgr: np.ndarray, masked_mode: bool = True) -> list[FaceRegion]:
    """
    Detect all faces in an image and extract face regions.

    Args:
        image_bgr: Input image in BGR format (OpenCV default).
        masked_mode: If True, crop only upper 60% of face (mask simulation).
                     If False, use the full face bounding box.

    Returns:
        List of FaceRegion objects, one per detected face.
    """
    if self._backend == "mediapipe":
        return self._detect_mediapipe(image_bgr, masked_mode)
    elif self._backend == "haar":
        return self._detect_haar(image_bgr, masked_mode)
    else:
        logger.warning("No face detection backend available")
        return []
'''

EXTRACT_REGIONS_CODE = r'''@staticmethod
def _extract_regions(
    image_bgr: np.ndarray,
    fx: int, fy: int, fw: int, fh: int,
    confidence: float,
    masked_mode: bool,
) -> FaceRegion | None:
    """
    Extract the full face and upper-face regions from the image.

    The upper face region is the top UPPER_FACE_RATIO (60%) of the face bbox,
    which contains forehead, eyebrows, and eyes - the regions visible above a mask.
    """
    h, w = image_bgr.shape[:2]

    # Clamp coordinates to image bounds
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
    )
'''

PREDICT_CODE = r'''def predict(self, face_image: np.ndarray) -> dict:
    """
    Predict emotion from a face (or upper-face) image.

    Args:
        face_image: BGR image of a face or upper-face region.

    Returns:
        {
            "dominant_emotion": str,
            "confidence": float (0-1),
            "all_emotions": {emotion: confidence, ...},
            "emoji": str
        }
    """
    if self.model is not None:
        return self._predict_keras(face_image)
    if self._fer is not None:
        return self._predict_fer(face_image)
    return self._predict_mock()

def _predict_keras(self, face_image: np.ndarray) -> dict:
    """Run inference with the custom Keras model."""
    import tensorflow as tf

    # Preprocess: resize to 48x48, convert to grayscale, normalize
    gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE))
    normalized = resized.astype(np.float32) / 255.0
    input_tensor = normalized.reshape(1, MODEL_INPUT_SIZE, MODEL_INPUT_SIZE, 1)

    # Predict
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

    return self._predict_mock(bias_emotion="neutral")
'''


def set_line_spacing(paragraph, spacing=1.5):
    """Set line spacing for a paragraph."""
    pf = paragraph.paragraph_format
    pf.line_spacing = spacing


def add_heading_custom(doc, text, level=1):
    """Add a heading with Times New Roman 14pt bold."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_line_spacing(p)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_body_text(doc, text):
    """Add body text with Times New Roman 14pt, 1.5 line spacing."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_line_spacing(p)
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def add_code_block(doc, code_text):
    """Add a code block with Courier New 10pt."""
    for line in code_text.strip().split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Courier New"
        run.font.size = Pt(10)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        # Light gray shading
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "F5F5F5")
        shading.set(qn("w:val"), "clear")
        p._element.get_or_add_pPr().append(shading)


def add_image_with_caption(doc, image_path, caption_text):
    """Add an image centered with a caption below."""
    # Image paragraph
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    if os.path.exists(image_path):
        run.add_picture(image_path, width=Inches(5.5))
    else:
        run.add_text(f"[Image not found: {image_path}]")

    # Caption
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_cap = cap.add_run(caption_text)
    run_cap.italic = True
    run_cap.font.name = "Times New Roman"
    run_cap.font.size = Pt(12)
    run_cap._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_line_spacing(cap)


def add_tech_item(doc, name, description):
    """Add a technology item: bold name + description."""
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    run_name = p.add_run(name + " - ")
    run_name.bold = True
    run_name.font.name = "Times New Roman"
    run_name.font.size = Pt(14)
    run_name._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    run_desc = p.add_run(description)
    run_desc.font.name = "Times New Roman"
    run_desc.font.size = Pt(14)
    run_desc._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    set_line_spacing(p)


def add_subheading(doc, text):
    """Add a subheading - bold italic 14pt."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.italic = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_line_spacing(p)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    return p


def generate_document():
    doc = Document()

    # ── Page margins ──
    section = doc.sections[0]
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)

    # ── Default font ──
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(14)

    # ══════════════════════════════════════════════
    # CHAPTER TITLE
    # ══════════════════════════════════════════════
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_p.add_run("ГЛАВА 3. РЕАЛИЗАЦИЯ СИСТЕМЫ РАСПОЗНАВАНИЯ ЭМОЦИЙ")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    set_line_spacing(title_p)
    title_p.paragraph_format.space_after = Pt(12)

    # ══════════════════════════════════════════════
    # 3.1 TOOLS AND TECHNOLOGIES
    # ══════════════════════════════════════════════
    add_heading_custom(doc, "3.1 Обзор использованных инструментов и технологий")

    add_body_text(doc, (
        "В данном разделе представлен обзор основных инструментов и технологий, "
        "использованных при разработке системы распознавания эмоций через медицинские маски. "
        "Выбор каждой технологии обусловлен требованиями проекта к производительности в реальном "
        "времени, точности распознавания и удобству развертывания."
    ))

    # Backend
    add_subheading(doc, "Серверная часть (Backend)")

    add_tech_item(doc, "Python 3.10",
        "основной язык программирования проекта. Python был выбран благодаря богатой "
        "экосистеме библиотек машинного обучения и компьютерного зрения. Поддержка "
        "асинхронного программирования (async/await) обеспечивает эффективную обработку "
        "WebSocket-соединений в реальном времени."
    )

    add_tech_item(doc, "FastAPI 0.115.6",
        "современный высокопроизводительный веб-фреймворк с встроенной поддержкой WebSocket. "
        "FastAPI обеспечивает автоматическую генерацию документации OpenAPI и валидацию данных "
        "через Pydantic. Асинхронная архитектура позволяет обрабатывать множество одновременных "
        "WebSocket-подключений без блокировки."
    )

    add_tech_item(doc, "TensorFlow/Keras >= 2.15.0",
        "фреймворк глубокого обучения для построения и обучения нейронных сетей. "
        "Keras API предоставляет удобный высокоуровневый интерфейс для создания сверточных "
        "нейронных сетей (CNN). Модель обучена классифицировать 7 базовых эмоций на основе "
        "изображений размером 48x48 пикселей в оттенках серого."
    )

    add_tech_item(doc, "MediaPipe 0.10.21",
        "библиотека от Google для детекции лиц в реальном времени. MediaPipe обеспечивает "
        "высокую точность обнаружения лиц даже при сложных условиях освещения и различных углах "
        "поворота головы. Работает значительно быстрее классических каскадов Хаара."
    )

    add_tech_item(doc, "OpenCV 4.10.0",
        "библиотека компьютерного зрения для обработки изображений и видеопотоков. "
        "Используется для декодирования/кодирования изображений, конвертации цветовых "
        "пространств, изменения размера и рисования аннотаций на кадрах."
    )

    add_tech_item(doc, "FER 22.5.1",
        "предобученная модель распознавания эмоций, используемая как резервный вариант. "
        "Библиотека FER предоставляет готовую к использованию модель классификации эмоций, "
        "что позволяет системе работать без необходимости обучения собственной модели."
    )

    add_tech_item(doc, "NumPy",
        "фундаментальная библиотека для научных вычислений в Python. Используется для "
        "эффективной работы с многомерными массивами изображений, нормализации данных "
        "и математических преобразований тензоров перед подачей в нейронную сеть."
    )

    add_tech_item(doc, "Pillow 11.1.0",
        "библиотека для обработки изображений, используемая для загрузки, конвертации "
        "и предварительной обработки изображений. Обеспечивает совместимость с различными "
        "форматами входных данных (JPEG, PNG, WebP)."
    )

    add_tech_item(doc, "websockets 12.0",
        "библиотека для поддержки протокола WebSocket, обеспечивающая двустороннюю "
        "связь между клиентом и сервером в реальном времени. Позволяет передавать "
        "видеокадры и результаты анализа с минимальной задержкой."
    )

    # Frontend
    add_subheading(doc, "Клиентская часть (Frontend)")

    add_tech_item(doc, "React 18.3.1",
        "библиотека для построения пользовательского интерфейса. React обеспечивает "
        "компонентную архитектуру и эффективное обновление DOM через виртуальный DOM. "
        "Хуки (useState, useEffect, useRef) используются для управления состоянием "
        "WebSocket-соединения и видеопотока."
    )

    add_tech_item(doc, "Vite 6.0.6",
        "современный инструмент сборки фронтенд-приложений. Vite обеспечивает "
        "мгновенный запуск сервера разработки благодаря использованию нативных ES-модулей "
        "и эффективную сборку для продакшена с помощью Rollup."
    )

    add_tech_item(doc, "Tailwind CSS 3.4.17",
        "утилитарный CSS-фреймворк для быстрой стилизации интерфейса. Tailwind позволяет "
        "создавать адаптивный дизайн без написания пользовательского CSS. "
        "Темная тема и анимации реализованы встроенными утилитами фреймворка."
    )

    add_tech_item(doc, "Recharts 2.15.0",
        "библиотека визуализации данных на основе D3.js для React. Используется для "
        "построения радарных диаграмм распределения эмоций и area-диаграмм временной "
        "шкалы изменения эмоционального состояния в реальном времени."
    )

    add_tech_item(doc, "react-dropzone 15.0.0",
        "компонент для загрузки файлов с поддержкой drag-and-drop. Обеспечивает удобный "
        "интерфейс загрузки изображений для анализа эмоций в режиме единичного снимка."
    )

    add_tech_item(doc, "Lucide React",
        "набор SVG-иконок для React-приложений. Используется для визуального оформления "
        "элементов интерфейса: кнопок, индикаторов статуса и навигационных элементов."
    )

    # DevOps
    add_subheading(doc, "DevOps")

    add_tech_item(doc, "Docker и Docker Compose",
        "инструменты контейнеризации для упрощения развертывания и изоляции окружения. "
        "Docker Compose оркестрирует два сервиса: backend (FastAPI) и frontend (React/Nginx). "
        "Контейнеризация гарантирует воспроизводимость окружения и упрощает развертывание на "
        "любом сервере."
    )

    # ══════════════════════════════════════════════
    # 3.2 DEVELOPMENT PROCESS
    # ══════════════════════════════════════════════
    add_heading_custom(doc, "3.2 Процесс разработки")

    # Architecture
    add_subheading(doc, "Архитектура системы")

    add_body_text(doc, (
        "Система построена на клиент-серверной архитектуре с разделением на серверную часть "
        "(FastAPI) и клиентскую часть (React). Взаимодействие между компонентами осуществляется "
        "по двум протоколам: REST API для загрузки единичных изображений и WebSocket для "
        "потоковой обработки видео с веб-камеры в реальном времени. Оркестрация всех сервисов "
        "выполняется с помощью Docker Compose, что обеспечивает единообразное развертывание."
    ))

    # Backend structure
    add_subheading(doc, "Структура серверной части")

    add_body_text(doc, (
        "Серверная часть состоит из четырех основных модулей: main.py - точка входа приложения, "
        "содержащая API-эндпоинты и WebSocket-обработчик; face_processor.py - модуль детекции "
        "лиц с использованием MediaPipe и резервного каскада Хаара; emotion_detector.py - модуль "
        "классификации эмоций с поддержкой нескольких бэкендов; train.py - скрипт обучения "
        "собственной модели CNN."
    ))

    add_body_text(doc, (
        "Ключевой особенностью системы является механизм резервных вариантов (fallback chain). "
        "Для детекции лиц система сначала пытается использовать MediaPipe, а при его "
        "недоступности переключается на каскад Хаара из OpenCV. Для классификации эмоций "
        "цепочка резервирования включает три уровня: собственная модель Keras, библиотека FER "
        "и демонстрационный режим (mock mode). Это обеспечивает работоспособность системы "
        "в различных окружениях."
    ))

    # Frontend structure
    add_subheading(doc, "Структура клиентской части")

    add_body_text(doc, (
        "Клиентская часть реализована как одностраничное приложение (SPA) на React и состоит "
        "из следующих компонентов: App.jsx - главный компонент с управлением состоянием "
        "приложения; WebcamCapture.jsx - компонент захвата видео с веб-камеры и потоковой "
        "передачи кадров через WebSocket; ImageUpload.jsx - компонент загрузки единичных "
        "изображений через REST API; EmotionDisplay.jsx - визуализация результатов в виде "
        "радарной диаграммы и столбчатых индикаторов; ResultHistory.jsx - временная шкала "
        "изменения эмоций."
    ))

    # Key innovation
    add_subheading(doc, "Ключевая инновация: анализ верхней части лица")

    add_body_text(doc, (
        "Главной инновацией проекта является параметр UPPER_FACE_RATIO = 0.60, определяющий "
        "долю верхней части лица, используемой для анализа эмоций в режиме маски. При активации "
        "данного режима система обрезает верхние 60% обнаруженной области лица, сохраняя только "
        "лоб, брови и глаза - те области, которые остаются видимыми при ношении медицинской маски. "
        "Это позволяет распознавать эмоции даже когда нижняя часть лица (нос и рот) скрыта маской."
    ))

    add_body_text(doc, (
        "Система классифицирует изображения по 7 базовым эмоциям: happy (радость), "
        "sad (грусть), angry (злость), surprise (удивление), fear (страх), "
        "disgust (отвращение) и neutral (нейтральное состояние). Каждой эмоции "
        "соответствует визуальный индикатор в виде эмодзи для удобного отображения результатов."
    ))

    # Modes
    add_subheading(doc, "Режимы работы")

    add_body_text(doc, (
        "Приложение поддерживает два режима работы. Первый - режим реального времени "
        "с использованием веб-камеры: кадры передаются через WebSocket-соединение "
        "с частотой примерно 2 кадра в секунду (FPS). Каждый кадр кодируется в формат "
        "base64 JPEG и отправляется на сервер для обработки. Второй режим - загрузка "
        "единичного изображения через REST API (POST /api/analyze), что позволяет "
        "детально проанализировать конкретную фотографию."
    ))

    # Model training
    add_subheading(doc, "Обучение модели")

    add_body_text(doc, (
        "Собственная модель представляет собой сверточную нейронную сеть (CNN) с четырьмя "
        "сверточными блоками, содержащими 64, 128, 256 и 512 фильтров соответственно. "
        "Входными данными являются изображения размером 48x48 пикселей в оттенках серого. "
        "Каждый блок включает два сверточных слоя с функцией активации ReLU, слой "
        "Batch Normalization, Max Pooling (2x2) и Dropout для регуляризации. Полносвязная "
        "часть состоит из двух Dense-слоев (512 и 256 нейронов) с выходным слоем Softmax "
        "для классификации по 7 категориям эмоций."
    ))

    # Code snippets
    add_subheading(doc, "Ключевые фрагменты кода")

    add_body_text(doc, (
        "Ниже представлены ключевые фрагменты исходного кода системы, демонстрирующие "
        "реализацию основных функциональных модулей."
    ))

    add_body_text(doc, "WebSocket-эндпоинт для потоковой обработки видео (main.py):")
    add_code_block(doc, WEBSOCKET_CODE)

    doc.add_paragraph()  # spacing

    add_body_text(doc, (
        "Метод detect_faces класса FaceProcessor выполняет обнаружение лиц "
        "с автоматическим выбором бэкенда (face_processor.py):"
    ))
    add_code_block(doc, DETECT_FACES_CODE)

    doc.add_paragraph()

    add_body_text(doc, (
        "Статический метод _extract_regions выполняет извлечение областей лица "
        "и обрезку верхней части для режима маски (face_processor.py):"
    ))
    add_code_block(doc, EXTRACT_REGIONS_CODE)

    doc.add_paragraph()

    add_body_text(doc, (
        "Метод predict класса EmotionDetector выполняет классификацию эмоций "
        "с поддержкой нескольких бэкендов (emotion_detector.py):"
    ))
    add_code_block(doc, PREDICT_CODE)

    # ══════════════════════════════════════════════
    # 3.3 DEMONSTRATION
    # ══════════════════════════════════════════════
    add_heading_custom(doc, "3.3 Демонстрация работы приложения")

    add_body_text(doc, (
        "В данном разделе продемонстрированы результаты работы системы распознавания "
        "эмоций. Представлены примеры анализа изображений с аннотациями, а также описан "
        "полный рабочий процесс использования приложения."
    ))

    # Image 1
    add_image_with_caption(doc, IMAGE_1,
        "Рис. 3.1. Результат распознавания эмоций: система обнаружила лицо и определила "
        "эмоциональное состояние с указанием уровня уверенности"
    )

    # Image 2
    add_image_with_caption(doc, IMAGE_2,
        "Рис. 3.2. Второй пример анализа эмоций: аннотированное изображение с выделенной "
        "областью лица и распознанной эмоцией"
    )

    add_body_text(doc, (
        "На рисунках 3.1 и 3.2 представлены результаты работы системы в режиме анализа "
        "загруженных изображений. Система автоматически обнаруживает лица, выделяет область "
        "анализа рамкой и отображает доминирующую эмоцию с процентом уверенности."
    ))

    # Workflow
    add_subheading(doc, "Рабочий процесс использования приложения")

    add_body_text(doc, (
        "Полный рабочий процесс использования системы распознавания эмоций "
        "состоит из следующих этапов:"
    ))

    workflow_steps = [
        "Пользователь выбирает режим работы: веб-камера или загрузка изображения.",
        ("В режиме веб-камеры кадры автоматически захватываются и отправляются "
         "через WebSocket-соединение каждые 500 миллисекунд."),
        ("MediaPipe обнаруживает лица на полученном изображении, определяя "
         "координаты ограничивающей рамки и уровень уверенности детекции."),
        ("Если включен режим маски, система обрезает верхние 60% обнаруженной "
         "области лица, сохраняя только лоб, брови и глаза."),
        ("Нейронная сеть (или библиотека FER) классифицирует выражение лица "
         "по 7 категориям эмоций, возвращая распределение вероятностей."),
        ("Результат отображается в пользовательском интерфейсе в виде "
         "радарной диаграммы распределения эмоций и временной шкалы "
         "изменения эмоционального состояния."),
        ("Пользователь может в любой момент переключаться между режимом маски "
         "(анализ верхней части лица) и режимом полного лица для сравнения "
         "результатов распознавания."),
    ]

    for i, step in enumerate(workflow_steps, 1):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(1.25)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(f"{i}. {step}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        set_line_spacing(p)

    add_body_text(doc, (
        "Таким образом, разработанная система предоставляет полнофункциональное решение "
        "для распознавания эмоций в реальном времени, способное работать как с полным "
        "изображением лица, так и с его верхней частью, что делает её применимой в условиях "
        "массового ношения медицинских масок."
    ))

    # Save
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"Document saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    generate_document()
"""PDF report generation for insurance claims."""

from __future__ import annotations

import io
import logging
from datetime import datetime
from pathlib import Path
from uuid import UUID

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from schemas import ClaimImage, Detection, Severity

logger = logging.getLogger(__name__)

REPORTS_DIR = Path(__file__).parent / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

SEVERITY_COLORS = {
    Severity.LOW: colors.Color(0.9, 0.9, 0.2),
    Severity.MEDIUM: colors.Color(1.0, 0.65, 0.0),
    Severity.HIGH: colors.Color(1.0, 0.2, 0.2),
}


def _get_image_for_report(image_path: str, max_width: float = 8 * cm) -> Image | None:
    """Load an image and scale it for the PDF."""
    p = Path(image_path)
    if not p.exists():
        logger.warning("Image not found: %s", image_path)
        return None

    try:
        with PILImage.open(p) as img:
            w, h = img.size
        aspect = h / w
        return Image(str(p), width=max_width, height=max_width * aspect)
    except Exception as e:
        logger.warning("Failed to load image %s: %s", image_path, e)
        return None


def _build_damage_table(detections: list[Detection]) -> Table:
    """Create a styled damage summary table."""
    header = ["#", "Тип повреждения / Damage Type", "Уверенность / Confidence", "Серьёзность / Severity", "Площадь %"]
    data = [header]

    for i, d in enumerate(detections, 1):
        data.append([
            str(i),
            d.label,
            f"{d.confidence:.1%}",
            d.severity.value.upper(),
            f"{d.area_percent:.1f}%",
        ])

    table = Table(data, colWidths=[1.2 * cm, 7 * cm, 3.5 * cm, 3 * cm, 2.5 * cm])

    style_commands: list = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]

    # Color-code severity cells
    for i, d in enumerate(detections, 1):
        bg = SEVERITY_COLORS.get(d.severity, colors.white)
        style_commands.append(("BACKGROUND", (3, i), (3, i), bg))

    table.setStyle(TableStyle(style_commands))
    return table


def generate_report(
    claim_id: UUID,
    images: list[ClaimImage],
    vehicle_info: str | None = None,
) -> str:
    """
    Generate a PDF report and return the file path.

    Args:
        claim_id: Unique claim identifier.
        images: List of ClaimImage with detections.
        vehicle_info: Optional vehicle description.

    Returns:
        Path to the generated PDF file.
    """
    filename = f"report_{claim_id}.pdf"
    filepath = REPORTS_DIR / filename

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        spaceAfter=6 * mm,
        textColor=colors.HexColor("#1e293b"),
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#334155"),
        spaceBefore=4 * mm,
        spaceAfter=3 * mm,
    )
    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )

    elements: list = []

    # ── Header ──
    elements.append(Paragraph("Отчёт о повреждениях ТС", title_style))
    elements.append(Paragraph("Insurance Claim — Damage Report", subtitle_style))

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    meta = f"""
    <b>Номер заявки / Claim ID:</b> {claim_id}<br/>
    <b>Дата / Date:</b> {now}<br/>
    """
    if vehicle_info:
        meta += f"<b>Транспортное средство / Vehicle:</b> {vehicle_info}<br/>"
    elements.append(Paragraph(meta, body_style))
    elements.append(Spacer(1, 6 * mm))

    # ── Per-image sections ──
    all_detections: list[Detection] = []

    for idx, claim_img in enumerate(images, 1):
        elements.append(Paragraph(f"Изображение / Image #{idx}", subtitle_style))

        # Side-by-side images
        img_data = []
        orig_rlab = _get_image_for_report(claim_img.original_image_url)
        annot_rlab = _get_image_for_report(claim_img.annotated_image_url)
        if orig_rlab and annot_rlab:
            img_table = Table([[orig_rlab, annot_rlab]], colWidths=[8.5 * cm, 8.5 * cm])
            img_table.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            elements.append(img_table)
            elements.append(Spacer(1, 2 * mm))
            caption = Table([["Оригинал / Original", "С разметкой / Annotated"]], colWidths=[8.5 * cm, 8.5 * cm])
            caption.setStyle(TableStyle([
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.grey),
            ]))
            elements.append(caption)
        elif orig_rlab:
            elements.append(orig_rlab)

        elements.append(Spacer(1, 4 * mm))

        if claim_img.detections:
            elements.append(Paragraph("Обнаруженные повреждения / Detected Damages", subtitle_style))
            elements.append(_build_damage_table(claim_img.detections))
            all_detections.extend(claim_img.detections)
        else:
            elements.append(Paragraph("Повреждения не обнаружены / No damages detected.", body_style))

        elements.append(Spacer(1, 6 * mm))

    # ── Summary ──
    elements.append(Paragraph("Итого / Summary", subtitle_style))

    severity_counts = {"low": 0, "medium": 0, "high": 0}
    for d in all_detections:
        severity_counts[d.severity.value] += 1

    summary_text = f"""
    <b>Всего повреждений / Total damages:</b> {len(all_detections)}<br/>
    <b>Высокая серьёзность / High severity:</b> {severity_counts['high']}<br/>
    <b>Средняя серьёзность / Medium severity:</b> {severity_counts['medium']}<br/>
    <b>Низкая серьёзность / Low severity:</b> {severity_counts['low']}<br/>
    """

    if severity_counts["high"] > 0:
        summary_text += "<br/><b>Рекомендация / Recommendation:</b> Требуется осмотр специалиста / Expert inspection required."
    elif severity_counts["medium"] > 0:
        summary_text += "<br/><b>Рекомендация / Recommendation:</b> Рекомендуется ремонт / Repair recommended."
    else:
        summary_text += "<br/><b>Рекомендация / Recommendation:</b> Незначительные повреждения / Minor damages."

    elements.append(Paragraph(summary_text, body_style))
    elements.append(Spacer(1, 10 * mm))

    # ── Footer ──
    footer_style = ParagraphStyle(
        "Footer", parent=styles["Normal"], fontSize=8, textColor=colors.grey, alignment=1,
    )
    elements.append(Paragraph("Сгенерировано системой AI Damage Detection / Generated by AI Damage Detection System", footer_style))

    doc.build(elements)
    logger.info("Report generated: %s", filepath)
    return str(filepath)

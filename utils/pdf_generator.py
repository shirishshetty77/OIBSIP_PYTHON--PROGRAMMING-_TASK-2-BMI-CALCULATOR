"""
PDF Report Generator
Creates a professional health report using ReportLab.
"""

import os
import io
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable,
                                    Image as RLImage)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

from utils.charts import bmi_history_chart, category_donut_chart


def generate_pdf_report(user: dict, insights: dict, records: list,
                         save_path: str = None) -> bytes:
    """
    Generate a PDF health report.

    Args:
        user:      dict with name, age, gender
        insights:  output of BMICalculator.get_health_insights()
        records:   list of bmi history dicts
        save_path: optional file path to save PDF

    Returns:
        PDF as bytes
    """
    if not REPORTLAB_AVAILABLE:
        raise ImportError("reportlab is not installed. Run: pip install reportlab")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm)

    GOLD  = colors.HexColor("#D4AF37")
    DARK  = colors.HexColor("#1A1A2E")
    CARD  = colors.HexColor("#16213E")
    WHITE = colors.white
    GREEN = colors.HexColor("#00E676")
    RED   = colors.HexColor("#FF1744")

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title", parent=styles["Title"],
                                 textColor=GOLD, fontSize=24, spaceAfter=6,
                                 alignment=TA_CENTER)
    h2_style = ParagraphStyle("H2", parent=styles["Heading2"],
                               textColor=GOLD, fontSize=14, spaceBefore=12, spaceAfter=4)
    body_style = ParagraphStyle("Body", parent=styles["Normal"],
                                textColor=colors.white, fontSize=10, leading=14)
    center_style = ParagraphStyle("Center", parent=styles["Normal"],
                                  textColor=colors.lightgrey, fontSize=9,
                                  alignment=TA_CENTER)

    story = []

    # ── Header ──────────────────────────────────────────────────────────────
    story.append(Paragraph("🏥 BMI Health Report", title_style))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        center_style
    ))
    story.append(HRFlowable(width="100%", thickness=1, color=GOLD, spaceAfter=16))

    # ── Profile ─────────────────────────────────────────────────────────────
    story.append(Paragraph("👤 User Profile", h2_style))
    profile_data = [
        ["Name", user.get("name", "—")],
        ["Age",  str(user.get("age", "—"))],
        ["Gender", user.get("gender", "—")],
        ["Report Date", datetime.now().strftime("%Y-%m-%d")],
    ]
    t = Table(profile_data, colWidths=[4*cm, 12*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (0,-1), CARD),
        ("BACKGROUND",  (1,0), (1,-1), DARK),
        ("TEXTCOLOR",   (0,0), (-1,-1), WHITE),
        ("FONTNAME",    (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 10),
        ("GRID",        (0,0), (-1,-1), 0.5, colors.HexColor("#2A2A4A")),
        ("ROWBACKGROUNDS", (0,0), (-1,-1), [CARD, DARK]),
        ("TOPPADDING",  (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    # ── BMI Results ─────────────────────────────────────────────────────────
    story.append(Paragraph("📊 BMI Results", h2_style))
    bmi        = insights["bmi"]
    category   = insights["category"]
    cat_color  = colors.HexColor(category["color"])

    bmi_data = [
        ["Metric", "Value"],
        ["BMI Score",       f"{bmi:.1f}"],
        ["Category",        f"{category['icon']} {category['label']}"],
        ["Ideal Weight",    f"{insights['ideal_weight_min']}–{insights['ideal_weight_max']} kg"],
        ["Daily Calories",  f"{insights['tdee']} kcal"],
        ["Water Intake",    f"{insights['water_intake']} L/day"],
        ["Exercise",        insights["exercise"]],
        ["Sleep",           insights["sleep"]],
    ]
    t2 = Table(bmi_data, colWidths=[6*cm, 10*cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND",   (0,0), (-1,0), GOLD),
        ("TEXTCOLOR",    (0,0), (-1,0), DARK),
        ("FONTNAME",     (0,0), (-1,0), "Helvetica-Bold"),
        ("BACKGROUND",   (0,1), (-1,-1), CARD),
        ("TEXTCOLOR",    (0,1), (-1,-1), WHITE),
        ("ROWBACKGROUNDS",(0,1),(-1,-1), [CARD, DARK]),
        ("GRID",         (0,0), (-1,-1), 0.5, colors.HexColor("#2A2A4A")),
        ("FONTSIZE",     (0,0), (-1,-1), 10),
        ("TOPPADDING",   (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
    ]))
    story.append(t2)
    story.append(Spacer(1, 12))

    # ── AI Insights ─────────────────────────────────────────────────────────
    story.append(Paragraph("🤖 AI Health Insights", h2_style))
    story.append(Paragraph(insights["main_message"], body_style))
    story.append(Spacer(1, 8))
    for tip in insights["tips"]:
        story.append(Paragraph(f"  {tip}", body_style))
    story.append(Spacer(1, 12))

    # ── Charts ───────────────────────────────────────────────────────────────
    if records:
        story.append(Paragraph("📈 BMI History Chart", h2_style))
        chart_bytes = bmi_history_chart(records)
        img = RLImage(io.BytesIO(chart_bytes), width=15*cm, height=7*cm)
        story.append(img)
        story.append(Spacer(1, 8))

    donut_bytes = category_donut_chart(bmi)
    donut_img   = RLImage(io.BytesIO(donut_bytes), width=7*cm, height=7*cm)
    story.append(Paragraph("BMI Category Distribution", h2_style))
    story.append(donut_img)

    # ── Footer ───────────────────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=GOLD))
    story.append(Paragraph(
        "This report is generated by BMI AI Application. "
        "Consult a healthcare professional for medical advice.",
        center_style
    ))

    doc.build(story)
    pdf_bytes = buf.getvalue()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "wb") as f:
            f.write(pdf_bytes)

    return pdf_bytes

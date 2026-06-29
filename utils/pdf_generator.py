from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import HorizontalBarChart

from datetime import datetime


styles = getSampleStyleSheet()


TITLE = styles["Heading1"]
TITLE.textColor = colors.darkblue
TITLE.alignment = 1

HEADING = styles["Heading2"]
HEADING.textColor = colors.HexColor("#0d6efd")

NORMAL = styles["BodyText"]


def generate_pdf(
    filename,
    patient_name,
    email,
    age,
    gender,
    risk,
    risk_percent,
    bmi,
    blood_pressure,
    glucose,
    cholesterol,
    diet,
    exercise,
    doctor
):

    doc = SimpleDocTemplate(filename, pagesize=A4)

    story = []

        # ===============================
    # HEADER
    # ===============================

    story.append(Paragraph("AI HEALTHCARE INTELLIGENCE PLATFORM", TITLE))
    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "<b>Medical Assessment Report</b>",
            HEADING
        )
    )

    story.append(Spacer(1, 20))

    # ===============================
    # PATIENT DETAILS
    # ===============================

    report_date = datetime.now().strftime("%d %B %Y")
    report_time = datetime.now().strftime("%I:%M %p")

    report_id = datetime.now().strftime("AI-%Y%m%d-%H%M%S")

    patient_data = [

        ["Patient Name", patient_name],
        ["Email", email],
        ["Age", str(age)],
        ["Gender", gender],
        ["Report Date", report_date],
        ["Report Time", report_time],
        ["Report ID", report_id]

    ]

    patient_table = Table(
        patient_data,
        colWidths=[140, 280]
    )

    patient_table.setStyle(

        TableStyle([

            ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#0d6efd")),

            ("TEXTCOLOR", (0,0), (0,-1), colors.white),

            ("BACKGROUND", (1,0), (1,-1), colors.whitesmoke),

            ("GRID", (0,0), (-1,-1), 1, colors.grey),

            ("BOTTOMPADDING", (0,0), (-1,-1), 8),

            ("TOPPADDING", (0,0), (-1,-1), 8),

            ("FONTNAME", (0,0), (-1,-1), "Helvetica-Bold")

        ])

    )

    story.append(patient_table)

    story.append(Spacer(1, 20))

        # ===============================
    # RISK SUMMARY
    # ===============================

    story.append(Paragraph("<b>Health Risk Summary</b>", HEADING))
    story.append(Spacer(1, 10))

    # Risk color
    if risk.upper() == "LOW RISK":
        risk_color = colors.green
    elif risk.upper() == "MEDIUM RISK":
        risk_color = colors.orange
    else:
        risk_color = colors.red

    risk_table = Table([
        ["Risk Level", risk],
        ["Risk Percentage", f"{risk_percent}%"]
    ], colWidths=[180, 240])

    risk_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#0d6efd")),
        ("TEXTCOLOR", (0,0), (0,-1), colors.white),

        ("BACKGROUND", (1,0), (1,0), risk_color),
        ("TEXTCOLOR", (1,0), (1,0), colors.white),

        ("BACKGROUND", (1,1), (1,1), colors.whitesmoke),

        ("GRID", (0,0), (-1,-1), 1, colors.grey),

        ("FONTNAME", (0,0), (-1,-1), "Helvetica-Bold"),

        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 8)

    ]))

    story.append(risk_table)

    story.append(Spacer(1, 20))

    # ===============================
    # HEALTH PARAMETERS
    # ===============================

    story.append(Paragraph("<b>Health Parameters</b>", HEADING))
    story.append(Spacer(1, 10))

    health_table = Table([

        ["Parameter", "Value"],

        ["BMI", str(bmi)],

        ["Blood Pressure", str(blood_pressure)],

        ["Glucose", str(glucose)],

        ["Cholesterol", str(cholesterol)]

    ], colWidths=[220, 200])

    health_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#198754")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("BACKGROUND", (0,1), (-1,-1), colors.beige),

        ("GRID", (0,0), (-1,-1), 1, colors.grey),

        ("FONTNAME", (0,0), (-1,-1), "Helvetica-Bold"),

        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("TOPPADDING", (0,0), (-1,-1), 8)

    ]))

    story.append(health_table)

    story.append(Spacer(1, 20))

        # ===============================
    # DIET PLAN
    # ===============================

    story.append(Paragraph("<b>🥗 Personalized Diet Plan</b>", HEADING))
    story.append(Spacer(1, 8))

    story.append(Paragraph(diet, NORMAL))

    story.append(Spacer(1, 15))


    # ===============================
    # EXERCISE PLAN
    # ===============================

    story.append(Paragraph("<b>🏃 Exercise Recommendation</b>", HEADING))
    story.append(Spacer(1, 8))

    story.append(Paragraph(exercise, NORMAL))

    story.append(Spacer(1, 15))


    # ===============================
    # DOCTOR ADVICE
    # ===============================

    story.append(Paragraph("<b>👨‍⚕ Doctor Recommendation</b>", HEADING))
    story.append(Spacer(1, 8))

    story.append(Paragraph(doctor, NORMAL))

    story.append(Spacer(1, 20))


    # ===============================
    # AI HEALTH ADVICE
    # ===============================

    story.append(Paragraph("<b>🤖 AI Health Advice</b>", HEADING))
    story.append(Spacer(1, 8))

    advice = f"""
Your predicted health risk is <b>{risk}</b> with an estimated
risk percentage of <b>{risk_percent}%</b>.

Maintain a healthy lifestyle, eat nutritious food,
exercise regularly, stay hydrated, and consult a qualified
doctor if you experience persistent symptoms.

This report is generated using Artificial Intelligence
and Machine Learning models.
"""

    story.append(Paragraph(advice, NORMAL))

    story.append(Spacer(1, 25))


    # ===============================
    # DISCLAIMER
    # ===============================

    disclaimer = """
<b>Disclaimer:</b><br/><br/>

This report is generated automatically by the AI Healthcare
Intelligence Platform using a Machine Learning model.

It is intended only for educational and informational purposes.
Please consult a qualified medical professional before making
any healthcare decisions.
"""

    story.append(Paragraph(disclaimer, NORMAL))

    story.append(Spacer(1, 30))


    # ===============================
    # FOOTER
    # ===============================

    footer = Paragraph(

        "<para align='center'>"
        "<font size='10'>"
        "<b>AI Healthcare Intelligence Platform</b><br/>"
        "Powered by Python • Flask • Machine Learning • SQLite<br/><br/>"
        "© 2026 All Rights Reserved"
        "</font>"
        "</para>",

        NORMAL

    )

    story.append(footer)


    # ===============================
    # BUILD PDF
    # ===============================

    doc.build(story)
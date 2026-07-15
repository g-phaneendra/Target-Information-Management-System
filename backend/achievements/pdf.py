import calendar
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

STYLES = getSampleStyleSheet()
CELL_STYLE = STYLES["BodyText"]
CELL_STYLE.fontSize = 8
CELL_STYLE.leading = 10

TABLE_HEADER_BG = colors.HexColor("#2C5F6F")
GRID_COLOR = colors.HexColor("#B9C0BA")


def _p(text):
    return Paragraph(str(text or ""), CELL_STYLE)


def _section_table(title, headers, rows, col_widths):
    elements = [Paragraph(f"<b>{title}</b>", STYLES["Heading3"])]
    if not rows:
        elements.append(Paragraph("No entries submitted for this section.", CELL_STYLE))
        elements.append(Spacer(1, 0.4 * cm))
        return elements

    data = [[Paragraph(f"<b>{h}</b>", CELL_STYLE) for h in headers]]
    data += rows
    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID_COLOR),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.5 * cm))
    return elements


def build_achievement_ack_pdf(achievement):
    """Plain, functional layout. Swap this function's internals for the real
    PMD document format once it is available; nothing else in the codebase
    needs to change."""

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=1.2 * cm, bottomMargin=1.2 * cm, leftMargin=1.2 * cm, rightMargin=1.2 * cm,
    )
    month_name = calendar.month_name[achievement.month]
    elements = []

    elements.append(Paragraph("NRSC Monthly Progress Report — Acknowledgement", STYLES["Title"]))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(_p(f"<b>Area / Entity:</b> {achievement.entity.name}"))
    elements.append(_p(f"<b>Month:</b> {month_name} {achievement.year}"))
    elements.append(_p(f"<b>Acknowledgement number:</b> {achievement.ack_number}"))
    elements.append(_p(f"<b>Submitted by:</b> {achievement.submitted_by.name} ({achievement.submitted_by.email})"))
    elements.append(_p(f"<b>Submitted at:</b> {achievement.submitted_at.strftime('%d %b %Y, %H:%M')}"))
    elements.append(Spacer(1, 0.6 * cm))

    elements += _section_table(
        "1. Major Project Deliverables & Key Milestones",
        ["Sl. No.", "Project Deliverable", "Target for the Month", "Status", "Remarks"],
        [[_p(d.serial_no), _p(d.deliverable), _p(d.monthly_target), _p(d.status), _p(d.remarks)]
         for d in achievement.deliverables.all()],
        [1.4 * cm, 6.5 * cm, 5 * cm, 2.6 * cm, 3.5 * cm],
    )
    elements += _section_table(
        "2. Major R&D Activities",
        ["Sl. No.", "R&D Activity", "Target for the Month", "Status", "Remarks"],
        [[_p(r.serial_no), _p(r.rd_activity), _p(r.monthly_target), _p(r.status), _p(r.remarks)]
         for r in achievement.rd_activities.all()],
        [1.4 * cm, 6.5 * cm, 5 * cm, 2.6 * cm, 3.5 * cm],
    )
    elements += _section_table(
        "3. Major Technical Infrastructure",
        ["Sl. No.", "TFI", "Target for the Month", "Status", "Remarks"],
        [[_p(i.serial_no), _p(i.infrastructure_activity), _p(i.monthly_target), _p(i.status), _p(i.remarks)]
         for i in achievement.infrastructure.all()],
        [1.4 * cm, 6.5 * cm, 5 * cm, 2.6 * cm, 3.5 * cm],
    )
    elements += _section_table(
        "4. Financial Targets",
        ["Sl. No.", "Budget Head", "Target (Rs. Lakhs)", "Achieved", "Remarks"],
        [[_p(f.serial_no), _p(f.budget_head), _p(f.expenditure_target_lakhs), _p(f.achieved_lakhs), _p(f.remarks)]
         for f in achievement.financials.all()],
        [1.4 * cm, 6.5 * cm, 3.5 * cm, 3.5 * cm, 4.1 * cm],
    )
    elements += _section_table(
        "5. Major Procurement (DoS approval cases)",
        ["Sl. No.", "Procurement Case", "Target for the Month", "Status", "Remarks"],
        [[_p(p.serial_no), _p(p.procurement_case), _p(p.monthly_target), _p(p.status), _p(p.remarks)]
         for p in achievement.procurement.all()],
        [1.4 * cm, 6.5 * cm, 5 * cm, 2.6 * cm, 3.5 * cm],
    )
    elements.append(Paragraph("<b>6. Any Other Remarks</b>", STYLES["Heading3"]))
    remarks = list(achievement.other_remarks.all())
    if remarks:
        for r in remarks:
            elements.append(_p(f"{r.serial_no}. {r.remark}"))
    else:
        elements.append(_p("No additional remarks submitted."))

    elements.append(Spacer(1, 1 * cm))
    elements.append(_p("Submitted to: Director, EDPO, ISRO HQ"))
    elements.append(_p("Copy to: Scientific Secretary, ISRO; Chairman, ISRO / Secretary, DoS, for kind information"))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()

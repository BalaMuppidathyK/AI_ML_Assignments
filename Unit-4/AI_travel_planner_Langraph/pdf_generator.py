
import os
import re

from xml.sax.saxutils import escape

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import inch


# ==========================================
# 1. FONT CONFIGURATION
# ==========================================

def register_fonts():

    font_path = "C:/Windows/Fonts/"

    regular = os.path.join(font_path, "times.ttf")
    bold = os.path.join(font_path, "timesbd.ttf")
    italic = os.path.join(font_path, "timesi.ttf")
    bold_italic = os.path.join(font_path, "timesbi.ttf")

    if all(os.path.exists(path) for path in
           [regular, bold, italic, bold_italic]):

        pdfmetrics.registerFont(
            TTFont("TimesNewRoman", regular)
        )

        pdfmetrics.registerFont(
            TTFont("TimesNewRoman-Bold", bold)
        )

        pdfmetrics.registerFont(
            TTFont("TimesNewRoman-Italic", italic)
        )

        pdfmetrics.registerFont(
            TTFont("TimesNewRoman-BoldItalic", bold_italic)
        )

        pdfmetrics.registerFontFamily(
            "TimesNewRoman",
            normal="TimesNewRoman",
            bold="TimesNewRoman-Bold",
            italic="TimesNewRoman-Italic",
            boldItalic="TimesNewRoman-BoldItalic"
        )

        return "TimesNewRoman"

    print("Times New Roman font files not found.")
    print("Using built-in Times Roman as fallback.")

    return "Times-Roman"


FONT = register_fonts()


# ==========================================
# 2. NORMALIZE AI RESPONSE
# ==========================================

def extract_text(data):

    """
    Converts Gemini / LangChain response content
    into a normal text string.
    """

    if isinstance(data, str):
        return data

    if isinstance(data, list):

        parts = []

        for block in data:

            if isinstance(block, dict):

                if block.get("type") == "text":
                    parts.append(block.get("text", ""))

                elif "text" in block:
                    parts.append(str(block["text"]))

            elif isinstance(block, str):
                parts.append(block)

        return "\n\n".join(parts)

    if isinstance(data, dict):
        return extract_text(data.get("text", ""))

    if hasattr(data, "content"):
        return extract_text(data.content)

    return str(data)


# ==========================================
# 3. PDF STYLES
# ==========================================

def create_styles():

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="MainTitle",
            fontName=FONT + "-Bold" if FONT == "TimesNewRoman"
            else "Times-Bold",
            fontSize=16,
            leading=24,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#17365D"),
            spaceAfter=12
        )
    )

    styles.add(
        ParagraphStyle(
            name="SideHeading",
            fontName=FONT + "-Bold" if FONT == "TimesNewRoman"
            else "Times-Bold",
            fontSize=14,
            leading=21,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#24476B"),
            spaceBefore=12,
            spaceAfter=7,
            keepWithNext=True
        )
    )

    styles.add(
        ParagraphStyle(
            name="BodyTextCustom",
            fontName=FONT,
            fontSize=12,
            leading=18,
            alignment=TA_LEFT,
            textColor=colors.HexColor("#222222"),
            spaceAfter=6
        )
    )

    styles.add(
        ParagraphStyle(
            name="BulletCustom",
            parent=styles["BodyTextCustom"],
            leftIndent=20,
            firstLineIndent=-10,
            spaceAfter=5
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableText",
            fontName=FONT,
            fontSize=10,
            leading=15,
            alignment=TA_LEFT
        )
    )

    styles.add(
        ParagraphStyle(
            name="TableHeader",
            fontName=FONT + "-Bold" if FONT == "TimesNewRoman"
            else "Times-Bold",
            fontSize=11,
            leading=16,
            textColor=colors.white,
            alignment=TA_CENTER
        )
    )

    styles.add(
        ParagraphStyle(
            name="FooterText",
            fontName=FONT,
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
    )

    return styles


# ==========================================
# 4. MARKDOWN TEXT FORMATTING
# ==========================================

def format_inline(text):

    text = escape(text.strip())

    # Bold text
    text = re.sub(
        r"\*\*(.*?)\*\*",
        r"<b>\1</b>",
        text
    )

    # Italic text
    text = re.sub(
        r"\*(.*?)\*",
        r"<i>\1</i>",
        text
    )

    return text


# ==========================================
# 5. TABLE GENERATION
# ==========================================

def create_table(rows, styles):

    table_data = []

    for row_index, row in enumerate(rows):

        formatted_row = []

        for cell in row:

            cell = cell.strip()

            cell = cell.replace("₹", "Rs. ")

            formatted = format_inline(cell)

            if row_index == 0:
                formatted_row.append(
                    Paragraph(formatted, styles["TableHeader"])
                )
            else:
                formatted_row.append(
                    Paragraph(formatted, styles["TableText"])
                )

        table_data.append(formatted_row)

    column_count = len(table_data[0])

    available_width = A4[0] - 1.2 * inch

    if column_count == 3:
        widths = [
            available_width * 0.24,
            available_width * 0.52,
            available_width * 0.24
        ]

    elif column_count == 2:
        widths = [
            available_width * 0.35,
            available_width * 0.65
        ]

    else:
        widths = [available_width / column_count] * column_count

    table = Table(
        table_data,
        colWidths=widths,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#24476B")),

            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#B7C9D6")),

            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),

            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F2F6FA")])
        ])
    )

    return table


# ==========================================
# 6. MARKDOWN CONTENT PARSER
# ==========================================

def parse_content(text, styles):

    elements = []

    lines = text.splitlines()

    paragraph_lines = []
    table_rows = []

    def flush_paragraph():

        if paragraph_lines:

            content = " ".join(paragraph_lines)

            elements.append(
                Paragraph(
                    format_inline(content),
                    styles["BodyTextCustom"]
                )
            )

            paragraph_lines.clear()

    def flush_table():

        if table_rows:

            elements.append(
                create_table(table_rows, styles)
            )

            elements.append(Spacer(1, 10))

            table_rows.clear()

    index = 0

    while index < len(lines):

        line = lines[index].strip()

        # Empty line
        if not line:

            flush_paragraph()
            flush_table()

            index += 1
            continue

        # Markdown table
        if line.startswith("|"):

            flush_paragraph()

            cells = [
                cell.strip()
                for cell in line.strip("|").split("|")
            ]

            # Skip markdown separator rows
            if all(
                re.fullmatch(r":?-{3,}:?", cell)
                for cell in cells
            ):
                index += 1
                continue

            table_rows.append(cells)

            index += 1
            continue

        # Headings
        if line.startswith("#"):

            flush_paragraph()
            flush_table()

            heading = re.sub(r"^#+\s*", "", line)

            elements.append(
                Paragraph(
                    format_inline(heading),
                    styles["SideHeading"]
                )
            )

            index += 1
            continue

        # Day-wise headings
        if re.match(r"Day\s+\d+", line, re.IGNORECASE):

            flush_paragraph()
            flush_table()

            elements.append(
                Paragraph(
                    format_inline(line),
                    styles["SideHeading"]
                )
            )

            index += 1
            continue

        # Horizontal separator
        if line.startswith("---"):

            flush_paragraph()
            flush_table()

            elements.append(
                HRFlowable(
                    width="100%",
                    thickness=0.6,
                    color=colors.lightgrey,
                    spaceBefore=6,
                    spaceAfter=8
                )
            )

            index += 1
            continue

        # Bullet points
        if line.startswith(("* ", "- ")):

            flush_paragraph()
            flush_table()

            bullet_text = line[2:].strip()

            elements.append(
                Paragraph(
                    "&#8226; " + format_inline(bullet_text),
                    styles["BulletCustom"]
                )
            )

            index += 1
            continue

        # Numbered points
        if re.match(r"^\d+\.\s", line):

            flush_paragraph()
            flush_table()

            elements.append(
                Paragraph(
                    format_inline(line),
                    styles["BulletCustom"]
                )
            )

            index += 1
            continue

        # Normal paragraph
        paragraph_lines.append(line)

        index += 1

    flush_paragraph()
    flush_table()

    return elements


# ==========================================
# 7. PAGE HEADER AND FOOTER
# ==========================================

def add_page_number(canvas, document):

    canvas.saveState()

    width, height = A4

    canvas.setStrokeColor(
        colors.HexColor("#B7C9D6")
    )

    canvas.line(
        0.6 * inch,
        0.55 * inch,
        width - 0.6 * inch,
        0.55 * inch
    )

    canvas.setFont(FONT, 9)

    canvas.setFillColor(colors.grey)

    canvas.drawString(
        0.6 * inch,
        0.35 * inch,
        "AI Travel Planner | Generated Travel Report"
    )

    canvas.drawRightString(
        width - 0.6 * inch,
        0.35 * inch,
        f"Page {document.page}"
    )

    canvas.restoreState()


# ==========================================
# 8. MAIN PDF GENERATOR
# ==========================================

def generate_travel_pdf(travel_plan):

    os.makedirs("output", exist_ok=True)

    file_path = os.path.join(
        "output",
        "Travel_Plan.pdf"
    )

    # Convert AI response into normal text
    text = extract_text(travel_plan)

    styles = create_styles()

    pdf = SimpleDocTemplate(
        file_path,
        pagesize=A4,

        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,

        topMargin=0.65 * inch,
        bottomMargin=0.8 * inch,

        title="AI Travel Plan",
        author="AI Travel Planner"
    )

    content = []

    # Main title
    content.append(
        Paragraph(
            "AI TRAVEL PLANNER",
            styles["MainTitle"]
        )
    )

    content.append(
        Paragraph(
            "PERSONALIZED TRAVEL REPORT",
            ParagraphStyle(
                "Subtitle",
                fontName=FONT,
                fontSize=12,
                leading=18,
                alignment=TA_CENTER,
                textColor=colors.grey,
                spaceAfter=15
            )
        )
    )

    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#24476B"),
            spaceAfter=15
        )
    )

    # Parsed travel information
    content.extend(
        parse_content(text, styles)
    )

    # Generate PDF
    pdf.build(
        content,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    return file_path

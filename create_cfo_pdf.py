from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, KeepTogether
)

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "reports" / "final_cfo_recommendation.md"
OUTPUT = ROOT / "reports" / "final_cfo_recommendation.pdf"

if not SOURCE.exists():
    raise FileNotFoundError(f"Missing source report: {SOURCE}")

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="Cover", fontName="Arial-Bold", fontSize=25,
    leading=32, alignment=1, textColor=colors.HexColor("#17365D"),
    spaceAfter=18
))
styles.add(ParagraphStyle(
    name="Subtitle", fontName="Arial", fontSize=11,
    leading=17, alignment=1, textColor=colors.HexColor("#555555")
))
styles.add(ParagraphStyle(
    name="Section", fontName="Arial-Bold", fontSize=15,
    leading=20, textColor=colors.HexColor("#17365D"),
    spaceBefore=14, spaceAfter=8, keepWithNext=True
))
styles.add(ParagraphStyle(
    name="Subsection", fontName="Arial-Bold", fontSize=11,
    leading=15, textColor=colors.HexColor("#24527A"),
    spaceBefore=10, spaceAfter=5, keepWithNext=True
))
styles.add(ParagraphStyle(
    name="Body2", fontName="Arial", fontSize=9.5,
    leading=14, spaceAfter=6
))
styles.add(ParagraphStyle(
    name="Bullet2", fontName="Arial", fontSize=9.5,
    leading=14, leftIndent=16, firstLineIndent=-9, spaceAfter=4
))
styles.add(ParagraphStyle(
    name="Cell", fontName="Arial", fontSize=8,
    leading=10
))
styles.add(ParagraphStyle(
    name="HeaderCell", fontName="Arial-Bold", fontSize=8,
    leading=10, textColor=colors.white
))

def clean_line(s):
    s = s.strip()
    s = re.sub(r"\\(?=[\[\].])", "", s)
    s = s.replace("\\\\", "")
    s = re.sub(r"\\(?=[#*_`|>-])", "", s)
    s = re.sub(r"\\(?=[A-Za-z])", "", s)
    s = re.sub(r"(?<=[A-Za-z0-9])\\(?=[\s:])", "", s)
    return s.strip()

def fmt(s):
    s = escape(s.strip())
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", r"<font name='Arial-Bold'>\1</font>", s)
    return s

def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor("#D9E2F3"))
    canvas.line(20*mm, 15*mm, w-20*mm, 15*mm)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(20*mm, 10*mm, "Zippto Night Owl | CFO Recommendation")
    canvas.drawRightString(w-20*mm, 10*mm, f"Page {doc.page}")
    canvas.restoreState()

lines = [clean_line(x) for x in SOURCE.read_text(encoding="utf-8-sig").splitlines()]
story = []

# Cover page
story.append(Spacer(1, 48*mm))
story.append(Paragraph("ZIPPTO NIGHT OWL", styles["Cover"]))
story.append(Paragraph("CFO Recommendation Report", styles["Cover"]))
story.append(Spacer(1, 8*mm))
story.append(Paragraph(
    "Business Performance | Night Delivery Unit Economics | Free Delivery Experiment",
    styles["Subtitle"]
))
story.append(Spacer(1, 15*mm))
story.append(Paragraph("Final Business Analysis | 16-Week Review", styles["Subtitle"]))
story.append(PageBreak())

i = 0
skipped_title = False

while i < len(lines):
    line = lines[i]

    if not line:
        i += 1
        continue

    # Markdown tables
    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c or "-") for c in cells):
                rows.append(cells)
            i += 1

        if rows:
            count = max(len(r) for r in rows)
            data = []
            for ri, row in enumerate(rows):
                row += [""] * (count - len(row))
                st = styles["HeaderCell"] if ri == 0 else styles["Cell"]
                data.append([Paragraph(fmt(c), st) for c in row])

            width = A4[0] - 40*mm
            table = Table(
                data,
                colWidths=[width/count]*count,
                repeatRows=1,
                splitByRow=0,
                hAlign="LEFT"
            )
            table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
                ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#C8D3E0")),
                ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                ("LEFTPADDING", (0,0), (-1,-1), 6),
                ("RIGHTPADDING", (0,0), (-1,-1), 6),
                ("TOPPADDING", (0,0), (-1,-1), 6),
                ("BOTTOMPADDING", (0,0), (-1,-1), 6),
                ("ROWBACKGROUNDS", (0,1), (-1,-1),
                 [colors.white, colors.HexColor("#F0F4F8")]),
            ]))
            story.append(KeepTogether([Spacer(1, 4), table, Spacer(1, 8)]))
        continue

    # Skip the original report title because the cover already has it
    if line.startswith("# ") and not skipped_title:
        skipped_title = True
        i += 1
        continue

    if line.startswith("### "):
        story.append(Paragraph(fmt(line[4:]), styles["Subsection"]))
    elif line.startswith("## "):
        story.append(Paragraph(fmt(line[3:]), styles["Section"]))
    elif line.startswith("# "):
        story.append(Paragraph(fmt(line[2:]), styles["Section"]))
    elif re.match(r"^[-*]\s+", line):
        item = re.sub(r"^[-*]\s+", "", line)
        story.append(Paragraph("• " + fmt(item), styles["Bullet2"]))
    elif re.match(r"^\d+\.\s+", line):
        story.append(Paragraph(fmt(line), styles["Bullet2"]))
    elif line in ("---", "***", "___"):
        story.append(Spacer(1, 5))
    else:
        story.append(Paragraph(fmt(line), styles["Body2"]))

    i += 1

doc = SimpleDocTemplate(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=20*mm,
    leftMargin=20*mm,
    topMargin=18*mm,
    bottomMargin=22*mm,
    title="Zippto Night Owl - CFO Recommendation",
    author="Zippto Business Analysis"
)

doc.build(story, onFirstPage=footer, onLaterPages=footer)

print("PDF regenerated successfully.")
print(f"Output: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size:,} bytes")


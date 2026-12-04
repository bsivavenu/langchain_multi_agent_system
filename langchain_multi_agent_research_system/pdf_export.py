"""Turn the markdown report (and critic feedback) into a nicely formatted PDF."""
import re
from datetime import date
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ACCENT = colors.HexColor("#4F46E5")
INK = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#6B7280")


def _styles():
    """Paragraph styles for the title, headings, body text and list items."""
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("t", parent=base["Title"], fontName="Helvetica-Bold",
                                fontSize=24, leading=29, textColor=INK, alignment=0, spaceAfter=6),
        "meta": ParagraphStyle("m", parent=base["Normal"], fontSize=9, textColor=MUTED, spaceAfter=10),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName="Helvetica-Bold",
                             fontSize=17, leading=21, textColor=ACCENT, spaceBefore=16, spaceAfter=6),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold",
                             fontSize=13.5, leading=17, textColor=INK, spaceBefore=12, spaceAfter=4),
        "h3": ParagraphStyle("h3", parent=base["Heading3"], fontName="Helvetica-Bold",
                             fontSize=11.5, leading=15, textColor=INK, spaceBefore=8, spaceAfter=3),
        "body": ParagraphStyle("b", parent=base["BodyText"], fontName="Helvetica",
                               fontSize=10.5, leading=15.5, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6),
        "bullet": ParagraphStyle("bl", parent=base["BodyText"], fontName="Helvetica",
                                 fontSize=10.5, leading=15, textColor=INK),
    }


def _inline(text: str) -> str:
    """Convert inline markdown (bold, italic, code, links) to ReportLab markup."""
    # Escape &, < and > first so they can't be mistaken for markup; then add our own tags
    text = escape(text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier" color="#B91C1C">\1</font>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  r'<link href="\2" color="#4F46E5"><u>\1</u></link>', text)
    # Bare URLs (not already inside a markdown link or tag) become clickable too
    text = re.sub(r"(?<![\"'>=])(https?://[^\s<)]+)",
                  r'<link href="\1" color="#4F46E5"><u>\1</u></link>', text)
    return text


def _markdown_to_flowables(md: str, s: dict) -> list:
    """Walk the markdown line by line and build PDF elements.

    Handles headings (#), bullet lists, numbered lists, horizontal rules and paragraphs.
    List items are collected in `bullets` and written out by flush() when the list ends.
    """
    flow, bullets, ordered = [], [], False

    def flush():
        # Write out any pending list items as one list, then reset
        nonlocal bullets, ordered
        if bullets:
            items = [ListItem(Paragraph(_inline(b), s["bullet"]), leftIndent=14) for b in bullets]
            flow.append(ListFlowable(items, bulletType="1" if ordered else "bullet",
                                     start=None if ordered else "•", leftIndent=14,
                                     bulletColor=ACCENT))
            flow.append(Spacer(1, 4))
        bullets, ordered = [], False

    for raw in md.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        if re.fullmatch(r"[-*_]{3,}", stripped):
            flush()
            flow.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#E5E7EB"),
                                   spaceBefore=6, spaceAfter=6))
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", stripped)
        if m:
            flush()
            level = min(len(m.group(1)), 3)
            flow.append(Paragraph(_inline(m.group(2)), s[f"h{level}"]))
            continue
        m = re.match(r"^[-*•]\s+(.*)", stripped)
        if m:
            if bullets and ordered:
                flush()
            bullets.append(m.group(1))
            continue
        m = re.match(r"^\d+[.)]\s+(.*)", stripped)
        if m:
            if bullets and not ordered:
                flush()
            ordered = True
            bullets.append(m.group(1))
            continue
        flush()
        flow.append(Paragraph(_inline(stripped), s["body"]))
    flush()
    return flow


def _footer(canvas, doc):
    """Draw the footer (app name and page number) on every page."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, "Multi-Agent Research System")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(path: str, topic: str, report: str, feedback: str = "") -> str:
    """Write a formatted PDF to `path` and return the path.

    Layout: banner and title block, the report, then (if given) the critic review on a new page.
    """
    s = _styles()
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=20 * mm, bottomMargin=20 * mm,
                            title=f"Research report: {topic}", author="Multi-Agent Research System")

    # drop a leading "Title: ..." line the writer sometimes adds; we render our own title block
    report = re.sub(r"^\s*Title:\s*.*\n", "", report, count=1)

    # Small coloured "RESEARCH REPORT" label above the title
    banner = Table([[Paragraph("RESEARCH REPORT", ParagraphStyle(
        "bn", fontName="Helvetica-Bold", fontSize=9, textColor=colors.white))]],
        colWidths=[40 * mm], rowHeights=[7 * mm])
    banner.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT),
                                ("LEFTPADDING", (0, 0), (-1, -1), 8), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    banner.hAlign = "LEFT"

    story = [banner, Spacer(1, 8), Paragraph(escape(topic), s["title"]),
             Paragraph(f"Generated {date.today():%B %d, %Y} &nbsp;•&nbsp; Search → Reader → Writer → Critic", s["meta"]),
             HRFlowable(width="100%", thickness=1.2, color=ACCENT, spaceAfter=8)]
    story += _markdown_to_flowables(report, s)

    if feedback.strip():
        story += [PageBreak(), Paragraph("Critic review", s["h1"])]
        story += _markdown_to_flowables(feedback, s)

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return path

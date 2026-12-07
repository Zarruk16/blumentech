#!/usr/bin/env python3
"""Generate Current Projects and Task Progress Report PDF."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor, white, black
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

OUT = "/Users/Dami/Desktop/Current_Projects_and_Task_Progress_Report.pdf"

NAVY = HexColor("#1B2A4A")
TEAL = HexColor("#2F6F7E")
LIGHT_BG = HexColor("#F4F7F8")
CARD_BG = HexColor("#F7F9FA")
BORDER = HexColor("#D8E0E4")
MUTED = HexColor("#5B6B7A")
GREEN = HexColor("#1F7A4D")
GREEN_BG = HexColor("#E7F5EE")
YELLOW = HexColor("#9A6B12")
YELLOW_BG = HexColor("#FBF1D8")
BLUE = HexColor("#2B5C8A")
BLUE_BG = HexColor("#E8F1F8")
GREY = HexColor("#5A6570")
GREY_BG = HexColor("#ECEFF1")
PRIORITY = HexColor("#1B3A5C")

PAGE_W, PAGE_H = A4
MARGIN_X = 16 * mm
CONTENT_W = PAGE_W - 2 * MARGIN_X


def draw_header(c, date_text):
    c.setFillColor(NAVY)
    c.rect(0, PAGE_H - 14 * mm, PAGE_W, 14 * mm, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(MARGIN_X, PAGE_H - 9 * mm, "PROJECT TRACKER")
    c.setFont("Helvetica", 9)
    c.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 9 * mm, date_text)


def draw_footer(c, page_num):
    y = 10 * mm
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.6)
    c.line(MARGIN_X, y + 5 * mm, PAGE_W - MARGIN_X, y + 5 * mm)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    c.drawString(MARGIN_X, y, "Current Projects and Task Progress Report")
    c.drawRightString(PAGE_W - MARGIN_X, y, f"Page {page_num}")


def wrap(text, font, size, width):
    return simpleSplit(text, font, size, width)


def badge(c, text, x, y, bg, fg):
    c.setFont("Helvetica-Bold", 7)
    tw = c.stringWidth(text, "Helvetica-Bold", 7)
    pad_x, pad_y = 5, 2.5
    bw, bh = tw + pad_x * 2, 10
    c.setFillColor(bg)
    c.roundRect(x - bw, y - 2, bw, bh, 2, fill=1, stroke=0)
    c.setFillColor(fg)
    c.drawString(x - bw + pad_x, y + 1, text)
    return bh


def status_style(status):
    s = status.upper()
    if "COMPLETED" in s and "NEARLY" not in s:
        return GREEN_BG, GREEN
    if "HOLD" in s:
        return GREY_BG, GREY
    if "PENDING" in s or "AWAITING" in s or "NEARLY" in s:
        return BLUE_BG, BLUE
    return YELLOW_BG, YELLOW


def draw_project_card(c, y, number, title, status, objective, progress):
    """Draw one project card. Returns new y (bottom)."""
    left = MARGIN_X
    inner_left = left + 5 * mm
    text_w = CONTENT_W - 8 * mm - 42 * mm

    obj_lines = wrap(objective, "Helvetica", 8.5, text_w + 30 * mm)
    prog_lines = wrap(progress, "Helvetica", 8.5, text_w + 30 * mm)
    body_h = 18 + 11 + len(obj_lines) * 11 + 14 + len(prog_lines) * 11 + 10
    card_h = max(48, body_h)

    # Card background
    c.setFillColor(CARD_BG)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.7)
    c.roundRect(left, y - card_h, CONTENT_W, card_h, 3, fill=1, stroke=1)

    # Teal accent bar
    c.setFillColor(TEAL)
    c.rect(left, y - card_h, 2.2 * mm, card_h, fill=1, stroke=0)

    # Title row
    title_y = y - 12
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(inner_left, title_y, f"{number}  {title}")

    bg, fg = status_style(status)
    badge(c, status, left + CONTENT_W - 4 * mm, title_y - 1, bg, fg)

    # Objective
    oy = title_y - 16
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(inner_left, oy, "Objective:")
    label_w = c.stringWidth("Objective: ", "Helvetica-Bold", 8)
    c.setFillColor(HexColor("#2A3540"))
    c.setFont("Helvetica", 8.5)
    first = True
    for line in obj_lines:
        if first:
            c.drawString(inner_left + label_w, oy, line)
            first = False
        else:
            oy -= 11
            c.drawString(inner_left, oy, line)

    # Progress
    py = oy - 14
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(inner_left, py, "Progress / actions:")
    label_w = c.stringWidth("Progress / actions: ", "Helvetica-Bold", 8)
    c.setFillColor(HexColor("#2A3540"))
    c.setFont("Helvetica", 8.5)
    first = True
    for line in prog_lines:
        if first:
            c.drawString(inner_left + label_w, py, line)
            first = False
        else:
            py -= 11
            c.drawString(inner_left, py, line)

    return y - card_h - 5 * mm


def draw_summary_card(c, x, y, w, h, title, color, count, detail):
    c.setFillColor(LIGHT_BG)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.7)
    c.roundRect(x, y - h, w, h, 3, fill=1, stroke=1)
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(x + 4 * mm, y - 8 * mm, title)
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(x + 4 * mm, y - 15 * mm, count)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7.5)
    for i, line in enumerate(wrap(detail, "Helvetica", 7.5, w - 8 * mm)):
        c.drawString(x + 4 * mm, y - 21 * mm - i * 9, line)


def card_block_height(objective, progress):
    text_w = CONTENT_W - 8 * mm - 42 * mm
    obj_lines = wrap(objective, "Helvetica", 8.5, text_w + 30 * mm)
    prog_lines = wrap(progress, "Helvetica", 8.5, text_w + 30 * mm)
    body_h = 18 + 11 + len(obj_lines) * 11 + 14 + len(prog_lines) * 11 + 10
    return max(48, body_h) + 5 * mm


def build():
    date_text = "25 OCTOBER 2026"
    c = canvas.Canvas(OUT, pagesize=A4)

    projects = [
        {
            "n": "01",
            "title": "Blumen Technologies - Email Migration to Zoho",
            "status": "COMPLETED",
            "objective": "Migrate company email accounts from Google Workspace to Zoho Mail.",
            "progress": "Email migration is complete. • Existing email import is complete.",
        },
        {
            "n": "02",
            "title": "BlumenPay - Email Migration to Zoho",
            "status": "IN PROGRESS",
            "objective": "Migrate BlumenPay email accounts from Google Workspace to Zoho Mail.",
            "progress": "Resolve domain verification. • Complete migration after verification succeeds.",
        },
        {
            "n": "03",
            "title": "Ultra App - Zoho Email Setup",
            "status": "PENDING / IN PROGRESS",
            "objective": "Create and configure email accounts for the Ultra App on Zoho Mail.",
            "progress": "Create required accounts. • Configure settings and test each account.",
        },
        {
            "n": "04",
            "title": "BlumenPay Project",
            "status": "IN PROGRESS",
            "objective": "Continue development and implementation of the BlumenPay project.",
            "progress": "Continue development. • Track outstanding work and upcoming milestones.",
        },
        {
            "n": "05",
            "title": "E-Invoice Project",
            "status": "IN PROGRESS",
            "objective": "Continue development and implementation of the E-Invoice project.",
            "progress": "Continue development. • Track pending features, fixes, and requirements.",
        },
        {
            "n": "06",
            "title": "BlumenBooking Project",
            "status": "ON HOLD",
            "objective": "Prepare the BlumenBooking project for a future restart.",
            "progress": "Review the current project state. • Identify remaining tasks before resuming development.",
        },
        {
            "n": "07",
            "title": "NCIR Project",
            "status": "IN PROGRESS",
            "objective": "Build and deliver the NCIR project web experience and related integrations.",
            "progress": "Main page and core front-end pages are done. • Needs and remaining requirements still need clarity. • API connection is pending.",
        },
        {
            "n": "08",
            "title": "TVET Project",
            "status": "AWAITING LAUNCH",
            "objective": "Complete and launch the TVET project after finishing front-end, UI, and API work.",
            "progress": "Front end and user interface are complete. • API connection is complete. • Awaiting proper launch.",
        },
        {
            "n": "09",
            "title": "Kaduna Electric - Dev Project Manager",
            "status": "IN PROGRESS",
            "objective": "Act as development project manager for Kaduna Electric.",
            "progress": "Development project management for Kaduna Electric is in progress.",
        },
        {
            "n": "10",
            "title": "The Reader's Hub (TRH) - Website",
            "status": "IN PROGRESS",
            "objective": "Design and build The Reader's Hub website.",
            "progress": "Website development for The Reader's Hub (TRH) is underway.",
        },
    ]

    # -------- PAGE 1 --------
    draw_header(c, date_text)
    y = PAGE_H - 22 * mm

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(MARGIN_X, y, "Current Projects")
    y -= 7 * mm
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9)
    c.drawString(MARGIN_X, y, "Task Progress Report  |  25 October 2026")
    y -= 7 * mm
    c.setFillColor(HexColor("#3A4A58"))
    c.setFont("Helvetica", 8.5)
    intro = "A consolidated view of email migration, account setup, and software development work."
    c.drawString(MARGIN_X, y, intro)
    y -= 10 * mm

    # Summary cards
    gap = 4 * mm
    card_w = (CONTENT_W - 2 * gap) / 3
    card_h = 30 * mm
    draw_summary_card(
        c, MARGIN_X, y, card_w, card_h, "COMPLETED", GREEN,
        "2 tasks", "Blumen Technologies email migration and import",
    )
    draw_summary_card(
        c, MARGIN_X + card_w + gap, y, card_w, card_h, "IN PROGRESS", BLUE,
        "8 workstreams", "BlumenPay, Ultra mail, E-Invoice, NCIR, TVET, Kaduna Electric and TRH",
    )
    draw_summary_card(
        c, MARGIN_X + 2 * (card_w + gap), y, card_w, card_h, "ON HOLD", GREY,
        "1 project", "BlumenBooking",
    )
    y -= card_h + 8 * mm

    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGIN_X, y, "Project details")
    y -= 6 * mm

    page_num = 1
    continued = False

    def new_page():
        nonlocal y, page_num, continued
        draw_footer(c, page_num)
        c.showPage()
        page_num += 1
        continued = True
        draw_header(c, date_text)
        y = PAGE_H - 22 * mm
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(MARGIN_X, y, "Project details — continued")
        y -= 6 * mm

    for p in projects:
        needed = card_block_height(p["objective"], p["progress"])
        if y - needed < 18 * mm:
            new_page()
        y = draw_project_card(
            c, y, p["n"], p["title"], p["status"], p["objective"], p["progress"]
        )

    priorities = [
        "Resolve the BlumenPay domain verification issue and complete its email migration.",
        "Create and configure Ultra App email accounts on Zoho Mail.",
        "Continue development of the BlumenPay and E-Invoice projects.",
        "Clarify remaining NCIR requirements and connect the project to the API.",
        "Prepare the TVET project for proper launch.",
        "Continue development project management for Kaduna Electric.",
        "Continue work on The Reader's Hub (TRH) website.",
        "Review the BlumenBooking project before resuming work.",
    ]
    priority_h = 8 * mm
    for item in priorities:
        lines = wrap(item, "Helvetica", 9, CONTENT_W - 8 * mm)
        priority_h += max(1, len(lines)) * 11 + 2
    if y - (priority_h + 28 * mm) < 18 * mm:
        draw_footer(c, page_num)
        c.showPage()
        page_num += 1
        draw_header(c, date_text)
        y = PAGE_H - 22 * mm

    # Priorities
    y -= 2 * mm
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGIN_X, y, "Current priorities")
    y -= 6 * mm
    c.setFont("Helvetica", 9)
    for i, item in enumerate(priorities, 1):
        c.setFillColor(PRIORITY)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(MARGIN_X, y, f"{i}.")
        c.setFont("Helvetica", 9)
        lines = wrap(item, "Helvetica", 9, CONTENT_W - 8 * mm)
        for j, line in enumerate(lines):
            c.drawString(MARGIN_X + 6 * mm, y - j * 11, line)
        y -= max(1, len(lines)) * 11 + 2

    # Overall status
    y -= 4 * mm
    c.setFillColor(NAVY)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGIN_X, y, "Overall status")
    y -= 4 * mm

    status_text = (
        "The Blumen Technologies email migration and mail import are complete. Current work is focused on "
        "BlumenPay domain verification and migration, Ultra App email setup, ongoing BlumenPay and E-Invoice "
        "development, NCIR front-end completion with pending API integration, and TVET launch readiness. "
        "Development project management for Kaduna Electric is underway, as is work on The Reader's Hub (TRH) "
        "website. BlumenBooking remains on hold."
    )
    status_lines = wrap(status_text, "Helvetica", 8.5, CONTENT_W - 10 * mm)
    box_h = 8 * mm + len(status_lines) * 11
    c.setFillColor(LIGHT_BG)
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.7)
    c.roundRect(MARGIN_X, y - box_h, CONTENT_W, box_h, 3, fill=1, stroke=1)
    c.setFillColor(TEAL)
    c.rect(MARGIN_X, y - box_h, 2.2 * mm, box_h, fill=1, stroke=0)
    c.setFillColor(HexColor("#2A3540"))
    c.setFont("Helvetica", 8.5)
    ty = y - 7 * mm
    for line in status_lines:
        c.drawString(MARGIN_X + 5 * mm, ty, line)
        ty -= 11

    draw_footer(c, page_num)
    c.save()
    print(OUT)


if __name__ == "__main__":
    build()

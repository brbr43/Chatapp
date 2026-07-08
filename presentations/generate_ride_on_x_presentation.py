from __future__ import annotations

import math
import os
import random
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT_DIR = Path(__file__).resolve().parent
OUT_FILE = OUT_DIR / "ride-on-x-project-defense.pptx"

SLIDE_W = 13.333333
SLIDE_H = 7.5

DARK = RGBColor(8, 12, 18)
PANEL = RGBColor(14, 22, 32)
WHITE = RGBColor(242, 248, 252)
MUTED = RGBColor(178, 195, 205)
BLUE = RGBColor(36, 156, 255)
GREEN = RGBColor(31, 210, 137)
CYAN = RGBColor(77, 220, 255)
AMBER = RGBColor(244, 184, 73)


def rgb_tuple(color: RGBColor) -> tuple[int, int, int]:
    return color[0], color[1], color[2]


def set_text(run, size: float, color: RGBColor = WHITE, bold: bool = False):
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold


def add_rect(slide, x, y, w, h, color: RGBColor, transparency=0, radius=False):
    shape_type = MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE if radius else MSO_AUTO_SHAPE_TYPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.fill.transparency = transparency
    shp.line.fill.background()
    return shp


def add_line(slide, x1, y1, x2, y2, color: RGBColor = BLUE, width=1.0, transparency=20):
    line = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(width)
    line.line.transparency = transparency
    return line


def add_title(slide, title: str, subtitle: str | None = None):
    box = slide.shapes.add_textbox(Inches(0.72), Inches(0.38), Inches(8.8), Inches(0.75))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.margin_left = 0
    run = p.add_run()
    run.text = title
    set_text(run, 25, WHITE, True)
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.75), Inches(1.05), Inches(10.6), Inches(0.45))
        stf = sub.text_frame
        stf.clear()
        sp = stf.paragraphs[0]
        sr = sp.add_run()
        sr.text = subtitle
        set_text(sr, 11.5, MUTED)
    add_rect(slide, 0.72, 1.28 if subtitle else 1.03, 1.25, 0.035, BLUE, 0)
    add_rect(slide, 2.03, 1.28 if subtitle else 1.03, 0.52, 0.035, GREEN, 0)


def add_footer(slide, idx: int):
    box = slide.shapes.add_textbox(Inches(0.74), Inches(7.08), Inches(4), Inches(0.22))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = "Ride-ON-X Project – Complete System Description"
    set_text(run, 7.5, MUTED)
    num = slide.shapes.add_textbox(Inches(12.25), Inches(7.05), Inches(0.65), Inches(0.28))
    ntf = num.text_frame
    ntf.clear()
    np = ntf.paragraphs[0]
    np.alignment = PP_ALIGN.RIGHT
    nr = np.add_run()
    nr.text = f"{idx:02d}"
    set_text(nr, 8, MUTED, True)


def add_bullets(slide, items, x, y, w, h, font_size=13.0, bullet=True, color=WHITE, gap=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        p.level = 0
        p.space_after = Pt(gap)
        p.font.name = "Aptos"
        p.font.size = Pt(font_size - (1.0 * level))
        p.font.color.rgb = color if level == 0 else MUTED
        if bullet:
            prefix = "• " if level == 0 else "   - "
            p.text = f"{prefix}{text}"
        else:
            p.text = text
    return box


def add_text(slide, text, x, y, w, h, size=14, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_text(run, size, color, bold)
    return box


def draw_cyclist(draw: ImageDraw.ImageDraw, cx, cy, scale, accent):
    wheel = int(58 * scale)
    lw = max(4, int(5 * scale))
    x1, x2 = cx - int(130 * scale), cx + int(90 * scale)
    y = cy + int(68 * scale)
    for x in (x1, x2):
        draw.ellipse((x - wheel, y - wheel, x + wheel, y + wheel), outline=accent, width=lw)
    seat = (cx - int(43 * scale), cy + int(4 * scale))
    handle = (cx + int(58 * scale), cy - int(6 * scale))
    crank = (cx - int(24 * scale), cy + int(64 * scale))
    for a, b in [
        ((x1, y), seat),
        (seat, crank),
        (crank, (x2, y)),
        ((x1, y), crank),
        (seat, handle),
        (handle, (x2, y)),
    ]:
        draw.line((a, b), fill=accent, width=lw)
    draw.ellipse((cx - int(4 * scale), cy - int(80 * scale), cx + int(42 * scale), cy - int(34 * scale)), outline=accent, width=lw)
    draw.line((cx + int(14 * scale), cy - int(30 * scale), cx - int(24 * scale), cy + int(14 * scale)), fill=accent, width=lw)
    draw.line((cx - int(24 * scale), cy + int(14 * scale), cx - int(52 * scale), cy + int(48 * scale)), fill=accent, width=lw)
    draw.line((cx - int(24 * scale), cy + int(14 * scale), cx + int(7 * scale), cy + int(58 * scale)), fill=accent, width=lw)
    draw.line((cx - int(1 * scale), cy - int(22 * scale), cx + int(58 * scale), cy - int(6 * scale)), fill=accent, width=lw)


def draw_chip(draw, x, y, size, accent):
    lw = max(3, size // 35)
    draw.rounded_rectangle((x, y, x + size, y + size), radius=size // 10, outline=accent, width=lw)
    inset = size // 4
    draw.rectangle((x + inset, y + inset, x + size - inset, y + size - inset), outline=accent, width=lw)
    step = size // 6
    for i in range(1, 6):
        p = y + i * step
        draw.line((x - step, p, x, p), fill=accent, width=lw)
        draw.line((x + size, p, x + size + step, p), fill=accent, width=lw)
        q = x + i * step
        draw.line((q, y - step, q, y), fill=accent, width=lw)
        draw.line((q, y + size, q, y + size + step), fill=accent, width=lw)


def draw_phone(draw, x, y, w, h, accent):
    lw = 5
    draw.rounded_rectangle((x, y, x + w, y + h), radius=28, outline=accent, width=lw)
    draw.line((x + 28, y + 56, x + w - 28, y + 56), fill=accent, width=2)
    draw.rounded_rectangle((x + 28, y + 96, x + w - 28, y + 178), radius=14, outline=accent, width=3)
    for i in range(4):
        yy = y + 220 + i * 48
        draw.line((x + 34, yy, x + w - 34, yy), fill=accent, width=3)
    draw.ellipse((x + w // 2 - 10, y + h - 36, x + w // 2 + 10, y + h - 16), outline=accent, width=3)


def draw_map(draw, w, h, accent):
    points = [(120, 780), (360, 650), (560, 725), (820, 480), (1040, 560), (1320, 310), (1620, 420), (1820, 250)]
    draw.line(points, fill=accent, width=9, joint="curve")
    for x, y in points[1::2]:
        draw.ellipse((x - 18, y - 18, x + 18, y + 18), fill=accent)
    for off in range(-2, 3):
        draw.line([(p[0], p[1] + off * 55) for p in points], fill=(55, 100, 125, 70), width=2)


def draw_road(draw, w, h, accent):
    horizon = int(h * 0.43)
    draw.polygon([(0, h), (w * 0.43, horizon), (w * 0.57, horizon), (w, h)], fill=(18, 24, 30, 190))
    for i in range(16):
        y1 = horizon + i * 42
        y2 = y1 + 22 + i * 4
        x1 = w / 2 - i * 7
        x2 = w / 2 + i * 7
        draw.line((x1, y1, x2, y2), fill=accent, width=4)
    draw.line((0, h - 20, w * 0.43, horizon), fill=(80, 160, 150, 120), width=5)
    draw.line((w, h - 20, w * 0.57, horizon), fill=(80, 160, 150, 120), width=5)


def draw_network(draw, w, h, accent):
    random.seed(12)
    nodes = [(random.randint(150, w - 150), random.randint(120, h - 120)) for _ in range(26)]
    for i, a in enumerate(nodes):
        for b in nodes[i + 1 :]:
            if math.dist(a, b) < 260:
                draw.line((a, b), fill=(accent[0], accent[1], accent[2], 72), width=2)
    for x, y in nodes:
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=accent)


def make_background(topic: str, idx: int, path: Path):
    w, h = 1920, 1080
    palettes = {
        "cycling": ((6, 12, 20), (10, 44, 58), (31, 210, 137)),
        "architecture": ((8, 12, 20), (24, 36, 62), (36, 156, 255)),
        "mobile": ((5, 12, 19), (13, 52, 55), (77, 220, 255)),
        "admin": ((9, 11, 19), (38, 34, 58), (36, 156, 255)),
        "ai": ((7, 11, 18), (20, 45, 62), (31, 210, 137)),
        "weather": ((6, 12, 20), (27, 52, 68), (77, 220, 255)),
        "store": ((8, 12, 18), (44, 35, 30), (244, 184, 73)),
        "safety": ((8, 11, 16), (46, 32, 32), (31, 210, 137)),
        "road": ((6, 10, 15), (28, 38, 42), (36, 156, 255)),
    }
    c1, c2, accent = palettes.get(topic, palettes["cycling"])
    img = Image.new("RGB", (w, h), c1)
    pix = img.load()
    for y in range(h):
        for x in range(w):
            t = (x / w) * 0.58 + (y / h) * 0.42
            pulse = 0.06 * math.sin((x + idx * 37) / 145) + 0.05 * math.cos((y + idx * 53) / 120)
            mix = max(0, min(1, t + pulse))
            pix[x, y] = tuple(int(c1[i] * (1 - mix) + c2[i] * mix) for i in range(3))
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    for x in range(-300, w + 300, 160):
        draw.line((x, 0, x + 520, h), fill=(255, 255, 255, 15), width=2)
    for y in range(80, h, 110):
        draw.line((0, y, w, y + int(40 * math.sin(y))), fill=(36, 156, 255, 17), width=1)
    if topic in {"cycling", "architecture"}:
        draw_cyclist(draw, 1480, 565, 1.45, accent + (150,))
        draw_road(draw, w, h, accent + (95,))
    if topic in {"mobile"}:
        draw_phone(draw, 1390, 165, 310, 650, accent + (150,))
        draw_map(draw, w, h, accent + (75,))
    if topic in {"ai", "architecture"}:
        draw_network(draw, w, h, accent + (120,))
        draw_chip(draw, 1310, 235, 280, accent + (140,))
    if topic in {"weather"}:
        draw_map(draw, w, h, accent + (75,))
        for cx, cy, r in [(1420, 325, 92), (1515, 325, 118), (1615, 348, 82)]:
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=accent + (135,), width=7)
        draw.line((1320, 430, 1700, 430), fill=accent + (135,), width=7)
    if topic in {"store", "admin"}:
        draw_chip(draw, 1350, 240, 260, accent + (125,))
        for i in range(3):
            x = 1240 + i * 190
            draw.rounded_rectangle((x, 615, x + 145, 745), radius=18, outline=accent + (120,), width=5)
            draw.line((x + 24, 660, x + 120, 660), fill=accent + (120,), width=4)
    if topic in {"safety", "road"}:
        draw_road(draw, w, h, accent + (125,))
        draw_cyclist(draw, 1460, 520, 1.18, accent + (135,))
        for x, y in [(1220, 705), (1510, 790), (1640, 640)]:
            draw.polygon([(x, y - 40), (x - 46, y + 42), (x + 46, y + 42)], outline=accent + (145,))
    blur = overlay.filter(ImageFilter.GaussianBlur(0.2))
    img = Image.alpha_composite(img.convert("RGBA"), blur)
    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette, "RGBA")
    max_r = min(w, h) // 2
    for r in range(0, max_r, 8):
        alpha = int((r / 760) ** 2 * 8)
        vd.rectangle((r, r, w - r, h - r), outline=(0, 0, 0, alpha), width=8)
    img = Image.alpha_composite(img, vignette)
    img.save(path)


def add_background(slide, bg_path: Path, idx: int):
    slide.shapes.add_picture(str(bg_path), Inches(0), Inches(0), Inches(SLIDE_W), Inches(SLIDE_H))
    add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, DARK, 18)
    add_rect(slide, 0.28, 0.22, 12.78, 7.05, DARK, 32, radius=True)
    add_footer(slide, idx)


def add_section_kicker(slide, text: str, x=0.76, y=1.55, color=GREEN):
    add_rect(slide, x, y, 1.1, 0.26, color, 0, radius=True)
    add_text(slide, text.upper(), x + 0.12, y + 0.045, 2.8, 0.18, 6.8, DARK, True)


def add_chip(slide, label, x, y, w=2.15, color=BLUE):
    shp = add_rect(slide, x, y, w, 0.42, PANEL, 8, radius=True)
    shp.line.color.rgb = color
    shp.line.transparency = 25
    add_text(slide, label, x + 0.12, y + 0.095, w - 0.24, 0.18, 8.2, WHITE, True, PP_ALIGN.CENTER)


def slide_title(prs, bg, idx, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, bg, idx)
    add_rect(slide, 0.72, 0.64, 6.9, 5.95, DARK, 13, radius=True)
    add_text(slide, "Ride-ON-X", 0.96, 1.14, 5.8, 0.65, 31, WHITE, True)
    add_rect(slide, 0.98, 1.9, 1.65, 0.05, BLUE, 0)
    add_rect(slide, 2.78, 1.9, 0.72, 0.05, GREEN, 0)
    add_text(slide, title, 0.98, 2.22, 5.95, 1.1, 19, WHITE, True)
    add_text(slide, subtitle, 0.98, 3.35, 5.9, 1.1, 13.2, MUTED)
    add_chip(slide, "Mobile Application", 0.98, 4.76, 2.3, BLUE)
    add_chip(slide, "Laravel Backend", 3.48, 4.76, 2.1, GREEN)
    add_chip(slide, "AI + Automation", 0.98, 5.32, 2.3, CYAN)
    add_chip(slide, "Smart Cycling", 3.48, 5.32, 2.1, BLUE)
    return slide


def content_slide(prs, bg, idx, title, kicker, sections, topic_color=BLUE, layout="single"):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, bg, idx)
    add_title(slide, title)
    add_section_kicker(slide, kicker, color=topic_color)
    if layout == "single":
        add_rect(slide, 0.72, 1.95, 8.08, 4.72, PANEL, 10, radius=True)
        y = 2.18
        for head, bullets in sections:
            add_text(slide, head, 1.02, y, 7.34, 0.32, 13.8, WHITE, True)
            add_bullets(slide, bullets, 1.08, y + 0.38, 7.28, 1.05 + 0.18 * len(bullets), 12.0, True, WHITE, 1)
            y += 0.62 + 0.29 * len(bullets)
    elif layout == "two":
        xs = [0.72, 6.55]
        for col, (head, bullets) in enumerate(sections[:2]):
            add_rect(slide, xs[col], 1.95, 5.75, 4.72, PANEL, 10, radius=True)
            add_text(slide, head, xs[col] + 0.28, 2.2, 5.14, 0.36, 13.5, WHITE, True)
            add_bullets(slide, bullets, xs[col] + 0.34, 2.68, 5.0, 3.62, 11.5, True, WHITE, 1)
    elif layout == "flow":
        add_rect(slide, 0.72, 1.88, 11.9, 4.9, PANEL, 13, radius=True)
        x0, y0 = 1.05, 2.28
        for i, (head, bullets) in enumerate(sections):
            col = i % 3
            row = i // 3
            x = x0 + col * 3.8
            y = y0 + row * 2.15
            add_rect(slide, x, y, 3.25, 1.54, DARK, 18, radius=True)
            add_text(slide, head, x + 0.18, y + 0.16, 2.86, 0.28, 11.2, WHITE, True)
            add_bullets(slide, bullets, x + 0.24, y + 0.52, 2.74, 0.82, 8.6, True, MUTED, 0)
            if i not in {2, 5} and i < len(sections) - 1:
                add_line(slide, x + 3.25, y + 0.78, x + 3.55, y + 0.78, topic_color, 1.6, 15)
    return slide


def quote_slide(prs, bg, idx, title, kicker, body, topic_color=BLUE):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, bg, idx)
    add_title(slide, title)
    add_section_kicker(slide, kicker, color=topic_color)
    add_rect(slide, 0.82, 2.0, 7.7, 3.85, PANEL, 9, radius=True)
    add_text(slide, body, 1.15, 2.38, 6.95, 2.55, 17.2, WHITE, True)
    add_text(slide, "Academic project defense / professional client presentation", 1.15, 5.18, 6.7, 0.38, 10.5, MUTED)
    return slide


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    slides = [
        ("title", "cycling", "Ride-ON-X Project – Complete System Description", "Comprehensive cycling platform combining smart ride management, AI-powered guidance, automation workflows, notifications, e-commerce, and administration."),
        ("quote", "cycling", "Overview", "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered services. The platform is designed to enhance the cycling experience by managing rides and events, tracking rider performance, improving safety, providing an integrated e-commerce store, and delivering intelligent pre-ride notifications."),
        ("content", "architecture", "1. System Architecture", "platform layers", [
            ("Mobile Application (Rider & Coach)", ["The mobile application allows users to browse and join rides, manage ride requests, receive notifications, monitor performance, and access the integrated online store."]),
            ("Laravel Backend (API & Business Logic)", ["User authentication and authorization", "Ride and user management", "Join/cancel ride business rules", "Shopping cart, wishlist, and order management", "Notification storage", "Sending push notifications through Firebase Cloud Messaging (FCM)"]),
        ], "two"),
        ("content", "admin", "1. System Architecture", "administration", [
            ("Filament Admin Panel", ["The administration dashboard enables administrators to manage the entire platform, including:", ("Products, categories, and brands", 1), ("Coupons and promotions", 1), ("Orders, payments, and delivery status", 1), ("Product reviews", 1), ("Group ride requests", 1), ("Other platform content and resources", 1)]),
        ], "single"),
        ("content", "ai", "1. System Architecture", "automation and AI", [
            ("Automation Workflows (n8n)", ["Automated workflows execute scheduled tasks before upcoming rides by:", ("Retrieving ride participants", 1), ("Calling AI services", 1), ("Sending generated results to the backend for storage", 1), ("Triggering notifications to users", 1)]),
            ("AI Layer (Gemini / Large Language Models)", ["AI generates personalized Arabic recommendations before each ride, including:", ("Health advice", 1), ("Weather-based clothing recommendations", 1), ("Safety guidance", 1), "The generated recommendations are based on rider information, ride details, and environmental conditions."]),
        ], "two"),
        ("content", "weather", "1. System Architecture", "weather and notifications", [
            ("Weather Service (e.g., Open-Meteo)", ["The weather service retrieves forecasts using the ride's starting coordinates and scheduled time, enabling personalized clothing and safety recommendations."]),
            ("Firebase Cloud Messaging (FCM)", ["FCM delivers push notifications to registered devices while keeping the complete notification history available inside the application (In-App Notifications)."]),
        ], "two"),
        ("content", "mobile", "2. Rider Features", "ride management", [
            ("Ride Management", ["Browse available rides", "View ride details", "Join rides", "Cancel participation within the allowed timeframe", "View ride history and results", "Receive ride-related notifications"]),
        ], "single"),
        ("content", "mobile", "2. Rider Features", "profile and requests", [
            ("User Profile", ["View and update account information", "Manage health and fitness information (when applicable)"]),
            ("Group Ride Requests", ["Users can:", ("Create private/group ride requests", 1), ("Track request status (Pending, Approved, Rejected)", 1), ("Edit requests while they remain pending", 1)]),
        ], "two"),
        ("content", "mobile", "2. Rider Features", "notifications", [
            ("Notifications", ["Receive push notifications", "View notification list", "Read notification details inside the application"]),
        ], "single"),
        ("content", "store", "2. Rider Features", "e-commerce store", [
            ("E-Commerce Store", ["The store includes:", ("Product catalog browsing", 1), ("Categories and brands", 1), ("Product details", 1), ("Customer reviews", 1), ("Shopping cart management", 1), ("Quantity updates", 1), ("Stock validation", 1)]),
            ("E-Commerce Store", [("Wishlist management", 1), ("Coupon application during checkout", 1), ("Order creation", 1), ("Order tracking", 1), ("Order cancellation (according to business rules)", 1), ("Product review submission", 1)]),
        ], "two"),
        ("content", "cycling", "3. Coach Features (If Enabled)", "coach operations", [
            ("Coaches can:", ["Sign in securely", "View assigned rides", "Monitor rider GPS locations", "Track attendance", "Handle ride exceptions", "Receive ride notifications"]),
        ], "single"),
        ("content", "admin", "4. Administration Features (Filament)", "store management", [
            ("Store Management", ["Administrators can manage:", ("Products", 1), ("Categories", 1), ("Brands", 1), ("Product activation/deactivation", 1), ("Product editing", 1), ("Product deletion", 1)]),
        ], "single"),
        ("content", "admin", "4. Administration Features (Filament)", "commercial controls", [
            ("Coupon Management", ["Support includes:", ("Percentage discounts", 1), ("Fixed amount discounts", 1), ("Validity periods", 1), ("Usage limits", 1)]),
            ("Order Management", ["Administrators can update:", ("Order status", 1), ("Payment status", 1), ("Delivery status", 1), ("Delivery dates", 1), ("Internal administrative notes", 1), "Order items and totals remain read-only."]),
        ], "two"),
        ("content", "admin", "4. Administration Features (Filament)", "reviews and requests", [
            ("Product Reviews", ["Administrators can:", ("Approve reviews", 1), ("Hide reviews", 1), ("Delete reviews", 1)]),
            ("Group Ride Requests", ["Administrators can:", ("View submitted requests", 1), ("Review request details", 1), ("Approve or reject requests", 1), ("Add administrative notes", 1), ("Prevent duplicate processing of completed requests", 1)]),
        ], "two"),
        ("content", "admin", "4. Administration Features (Filament)", "platform content", [
            ("Platform Content Management", ["Additional resources managed through Filament include:", ("Rides", 1), ("Participants", 1), ("Events", 1), ("Coaches", 1), ("Memories", 1), ("Fitness records", 1), ("Other platform resources", 1)]),
        ], "single"),
        ("content", "ai", "5. Automation & Artificial Intelligence", "scheduled intelligence", [
            ("Before each scheduled ride", ["n8n automatically executes predefined workflows."]),
            ("Health Tip Workflow", ["The workflow:", ("Retrieves participants of upcoming rides", 1), ("Reads ride information", 1), ("Retrieves rider fitness profiles (if available)", 1)]),
        ], "two"),
        ("content", "ai", "5. Automation & Artificial Intelligence", "health tip workflow", [
            ("Health Tip Workflow", ["Generates personalized health advice in Arabic using AI", "Sends the generated recommendation to the backend", "Stores it as a pre_ride_health_tip notification", "Sends push notifications through FCM (if enabled)", "Prevents duplicate notifications within a configured time window"]),
        ], "single"),
        ("content", "weather", "5. Automation & Artificial Intelligence", "weather and clothing workflow", [
            ("Weather & Clothing Workflow", ["The workflow:", ("Retrieves ride information and participants", 1), ("Obtains ride coordinates and start time", 1), ("Requests weather forecasts", 1), "Generates an AI summary including:", ("Weather conditions", 1), ("Recommended clothing", 1), ("Safety precautions", 1)]),
            ("Notification delivery", ["Sends the generated advice to the backend", "Stores it as a pre_ride_weather notification", "Optionally sends a push notification through FCM", "Even when push notifications are disabled, all generated notifications remain accessible inside the application."]),
        ], "two"),
        ("content", "safety", "6. Road Safety & Road Condition Analysis (If Included)", "intelligent road monitoring", [
            ("Platform capability", ["The platform supports intelligent road monitoring through smartphone sensors."]),
            ("Road Tracking Mode", ["The mobile application collects:", ("GPS location", 1), ("Accelerometer data", 1), ("Gyroscope data", 1), "The collected information is transmitted to the backend."]),
        ], "two"),
        ("content", "road", "6. Road Safety & Road Condition Analysis (If Included)", "deep learning classification", [
            ("Deep Learning Road Classification", ["An LSTM deep learning model classifies road conditions into categories such as:", ("Normal road", 1), ("Pothole", 1), ("Speed bump", 1)]),
            ("When an obstacle is detected", ["Its location is stored in the database.", "It may be displayed on the map.", "It can be used for future safety alerts.", "If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification."]),
        ], "two"),
        ("content", "cycling", "7. Expected Project Outcomes", "delivered value", [
            ("Ride-ON-X delivers:", ["A fully organized cycling experience with rides, events, groups, and performance tracking.", "A complete e-commerce experience from browsing products to placing orders and submitting reviews.", "Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.", "Reliable notifications through both in-app storage and Firebase Cloud Messaging.", "Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management."]),
        ], "single"),
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for idx, data in enumerate(slides, start=1):
            kind = data[0]
            topic = data[1]
            bg = tmp / f"bg_{idx:02d}_{topic}.png"
            make_background(topic, idx, bg)
            if kind == "title":
                _, _, title, subtitle = data
                slide_title(prs, bg, idx, title, subtitle)
            elif kind == "quote":
                _, _, title, body = data
                quote_slide(prs, bg, idx, title, "project context", body, GREEN)
            else:
                _, _, title, kicker, sections, layout = data
                color = GREEN if topic in {"cycling", "ai", "safety", "road"} else BLUE
                if topic == "store":
                    color = AMBER
                if topic == "weather":
                    color = CYAN
                content_slide(prs, bg, idx, title, kicker, sections, color, layout)

    prs.save(OUT_FILE)


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_deck()
    print(f"Created {OUT_FILE}")

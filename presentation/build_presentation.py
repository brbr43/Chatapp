#!/usr/bin/env python3
"""
Ride-ON-X — project defense presentation builder.

Generates RideONX_Presentation.pptx with a modern dark technology + cycling
theme. Full-screen AI-generated backgrounds are pre-darkened with gradient
overlays so text stays readable, and content follows the exact structure and
order of the project description.
"""

import copy
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(HERE, "backgrounds_raw")
BG_DIR = os.path.join(HERE, "backgrounds")
OUT_PPTX = os.path.join(HERE, "RideONX_Presentation.pptx")

# ---------------------------------------------------------------- palette ---
INK = RGBColor(0x0A, 0x0E, 0x14)          # near-black
PANEL = RGBColor(0x0E, 0x15, 0x20)        # dark panel
PANEL_2 = RGBColor(0x12, 0x1B, 0x29)      # slightly lighter panel
BLUE = RGBColor(0x38, 0xBD, 0xF8)         # sky blue accent
BLUE_DEEP = RGBColor(0x25, 0x63, 0xEB)    # deep blue
GREEN = RGBColor(0x34, 0xD3, 0x99)        # emerald green accent
WHITE = RGBColor(0xF3, 0xF7, 0xFC)        # heading white
MIST = RGBColor(0xC7, 0xD3, 0xE2)         # body text
MUTED = RGBColor(0x8C, 0x9D, 0xB3)        # secondary text
LINE = RGBColor(0x2A, 0x3A, 0x50)         # hairline strokes

FONT = "Calibri"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# ------------------------------------------------------- image preparation --

def prepare_backgrounds():
    """Darken raw generated images with a vertical gradient + global dim so
    white text is always readable on top of them."""
    os.makedirs(BG_DIR, exist_ok=True)
    for name in sorted(os.listdir(RAW_DIR)):
        if not name.endswith(".png"):
            continue
        src = Image.open(os.path.join(RAW_DIR, name)).convert("RGB")
        src = src.resize((1920, 1080), Image.LANCZOS)
        src = ImageEnhance.Brightness(src).enhance(0.72)
        src = ImageEnhance.Color(src).enhance(0.9)

        # vertical gradient: darker at top (title zone) and bottom (footer)
        grad = Image.new("L", (1, 1080))
        for y in range(1080):
            t = y / 1079.0
            top = int(150 * max(0.0, 1.0 - t * 2.2))
            bottom = int(170 * max(0.0, (t - 0.55) / 0.45))
            grad.putpixel((0, y), min(210, 70 + top + bottom))
        grad = grad.resize((1920, 1080))
        black = Image.new("RGB", (1920, 1080), (7, 10, 15))
        out = Image.composite(black, src, grad)
        out = out.filter(ImageFilter.GaussianBlur(0.4))
        out.save(os.path.join(BG_DIR, name), "PNG")


def bg(name):
    return os.path.join(BG_DIR, name)

# ------------------------------------------------------------ pptx helpers --

def _set_font(run, size, color, bold=False, italic=False, spacing=None):
    f = run.font
    f.name = FONT
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", FONT)
    if spacing is not None:
        rPr.set("spc", str(spacing))


def _fill_alpha(shape, pct):
    """Set solid-fill transparency (pct = opacity 0..100)."""
    alpha = str(int(pct * 1000))
    srgb = shape.fill.fore_color._xFill.find(qn("a:srgbClr"))
    el = srgb.makeelement(qn("a:alpha"), {"val": alpha})
    srgb.append(el)


def add_rect(slide, x, y, w, h, fill, opacity=100, line=None, line_w=0.75,
             round_=False, radius=0.06):
    shp_type = MSO_SHAPE.ROUNDED_RECTANGLE if round_ else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shp_type, x, y, w, h)
    if round_:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if opacity < 100:
        _fill_alpha(sh, opacity)
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    return sh


def add_text(slide, x, y, w, h, lines, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, wrap=True, line_spacing=1.0,
             space_after=0):
    """lines: list of paragraphs; each paragraph is a list of run dicts:
    {t, size, color, bold, italic, spacing}."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for spec in para:
            r = p.add_run()
            r.text = spec["t"]
            _set_font(r, spec.get("size", 14), spec.get("color", MIST),
                      spec.get("bold", False), spec.get("italic", False),
                      spec.get("spacing"))
    return tb


def add_background(slide, image_path):
    pic = slide.shapes.add_picture(image_path, 0, 0, SLIDE_W, SLIDE_H)
    slide.shapes._spTree.remove(pic._element)
    slide.shapes._spTree.insert(2, pic._element)
    return pic


def add_footer(slide, n, total):
    add_rect(slide, Inches(0.55), Inches(7.08), Inches(0.32), Pt(2.2), GREEN)
    add_text(slide, Inches(0.95), Inches(6.94), Inches(4), Inches(0.3),
             [[{"t": "RIDE-ON-X", "size": 9, "color": MUTED, "bold": True,
                "spacing": 300}]])
    add_text(slide, Inches(12.0), Inches(6.94), Inches(0.85), Inches(0.3),
             [[{"t": f"{n:02d} / {total:02d}", "size": 9, "color": MUTED,
                "bold": True}]], align=PP_ALIGN.RIGHT)


def add_header(slide, kicker, title, accent=BLUE):
    add_text(slide, Inches(0.55), Inches(0.42), Inches(10), Inches(0.32),
             [[{"t": kicker.upper(), "size": 12, "color": accent, "bold": True,
                "spacing": 340}]])
    add_text(slide, Inches(0.55), Inches(0.74), Inches(12.2), Inches(0.9),
             [[{"t": title, "size": 31, "color": WHITE, "bold": True}]])
    add_rect(slide, Inches(0.58), Inches(1.46), Inches(0.85), Pt(3), accent)
    add_rect(slide, Inches(1.52), Inches(1.46), Inches(0.28), Pt(3), GREEN
             if accent != GREEN else BLUE)


def icon_chip(slide, x, y, glyph, color, d=0.44, glyph_size=15):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = color
    _fill_alpha(c, 18)
    c.line.color.rgb = color
    c.line.width = Pt(1.1)
    c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = glyph
    _set_font(r, glyph_size, color, bold=True)
    return c


def card(slide, x, y, w, h, title, items, glyph, accent, item_size=12.5,
         title_size=15, note=None, opacity=72):
    add_rect(slide, x, y, w, h, PANEL, opacity=opacity, line=LINE,
             line_w=0.75, round_=True, radius=0.055)
    add_rect(slide, x, y, Inches(0.055), h, accent, round_=False)
    icon_chip(slide, x + Inches(0.24), y + Inches(0.2), glyph, accent)
    add_text(slide, x + Inches(0.82), y + Inches(0.24), w - Inches(1.0),
             Inches(0.4),
             [[{"t": title, "size": title_size, "color": WHITE, "bold": True}]])
    paras = []
    for it in items:
        paras.append([
            {"t": "▸  ", "size": item_size, "color": accent, "bold": True},
            {"t": it, "size": item_size, "color": MIST},
        ])
    if note:
        paras.append([{"t": note, "size": item_size - 1, "color": MUTED,
                       "italic": True}])
    add_text(slide, x + Inches(0.3), y + Inches(0.78), w - Inches(0.55),
             h - Inches(0.95), paras, line_spacing=1.04, space_after=5)


def step_row(slide, x, y, w, n, text, accent, size=13, h=0.5):
    badge = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y + Inches(0.02),
                                   Inches(0.4), Inches(0.4))
    badge.fill.solid()
    badge.fill.fore_color.rgb = accent
    badge.line.fill.background()
    badge.shadow.inherit = False
    tf = badge.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(n)
    _set_font(r, 14, INK, bold=True)
    add_text(slide, x + Inches(0.62), y, w - Inches(0.62), Inches(h),
             [[{"t": text, "size": size, "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)

# ------------------------------------------------------------------ build ---

TOTAL = 25


def new_slide(prs, image):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, bg(image))
    return slide


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    n = [0]

    def start(image):
        n[0] += 1
        s = new_slide(prs, image)
        return s

    # ============================================================ 1 · TITLE
    s = start("bg_hero.png")
    add_rect(s, Inches(0.55), Inches(2.02), Inches(0.62), Pt(3.2), GREEN)
    add_rect(s, Inches(1.26), Inches(2.02), Inches(0.2), Pt(3.2), BLUE)
    add_text(s, Inches(0.55), Inches(1.42), Inches(8), Inches(0.4),
             [[{"t": "GRADUATION PROJECT DEFENSE", "size": 13, "color": GREEN,
                "bold": True, "spacing": 380}]])
    add_text(s, Inches(0.5), Inches(2.2), Inches(11.5), Inches(1.6),
             [[{"t": "Ride-", "size": 66, "color": WHITE, "bold": True},
               {"t": "ON", "size": 66, "color": BLUE, "bold": True},
               {"t": "-X", "size": 66, "color": GREEN, "bold": True}]])
    add_text(s, Inches(0.55), Inches(3.5), Inches(10.5), Inches(0.6),
             [[{"t": "A Comprehensive AI-Powered Cycling Platform",
                "size": 22, "color": MIST}]])
    chips = ["Mobile Application", "Laravel Backend", "Filament Admin Panel",
             "n8n Automation", "AI-Powered Services"]
    cx = Inches(0.55)
    for i, c in enumerate(chips):
        w = Inches(0.34 + 0.115 * len(c))
        ch = add_rect(s, cx, Inches(4.42), w, Inches(0.44), PANEL, opacity=70,
                      line=BLUE if i % 2 == 0 else GREEN, line_w=1,
                      round_=True, radius=0.5)
        tf = ch.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = c
        _set_font(r, 11.5, WHITE, bold=True)
        cx += w + Inches(0.18)
    add_text(s, Inches(0.55), Inches(6.55), Inches(9), Inches(0.4),
             [[{"t": "Smart rides  ·  Safer roads  ·  Connected riders",
                "size": 13, "color": MUTED, "spacing": 120}]])
    add_footer(s, n[0], TOTAL)

    # ========================================================= 2 · OVERVIEW
    s = start("bg_riders.png")
    add_header(s, "Introduction", "Overview", GREEN)
    add_rect(s, Inches(0.55), Inches(1.85), Inches(7.4), Inches(3.3), PANEL,
             opacity=70, line=LINE, round_=True, radius=0.04)
    add_text(s, Inches(0.9), Inches(2.15), Inches(6.75), Inches(2.9),
             [[{"t": "Ride-ON-X", "size": 15.5, "color": GREEN, "bold": True},
               {"t": " is a comprehensive cycling platform consisting of a ",
                "size": 15.5, "color": MIST},
               {"t": "mobile application, Laravel backend, Filament admin "
                     "panel, n8n automation workflows, and AI-powered "
                     "services", "size": 15.5, "color": WHITE, "bold": True},
               {"t": ".", "size": 15.5, "color": MIST}],
              [{"t": "", "size": 8, "color": MIST}],
              [{"t": "The platform is designed to enhance the cycling "
                     "experience by managing rides and events, tracking rider "
                     "performance, improving safety, providing an integrated "
                     "e-commerce store, and delivering intelligent pre-ride "
                     "notifications.", "size": 15.5, "color": MIST}]],
             line_spacing=1.18, space_after=6)
    pillars = [("⚑", "Rides & Events", BLUE),
               ("↗", "Performance Tracking", GREEN),
               ("✚", "Rider Safety", BLUE),
               ("⬢", "E-Commerce Store", GREEN),
               ("✦", "Intelligent Pre-Ride Notifications", BLUE)]
    py = Inches(1.85)
    for glyph, label, color in pillars:
        add_rect(s, Inches(8.25), py, Inches(4.5), Inches(0.58), PANEL,
                 opacity=72, line=LINE, round_=True, radius=0.16)
        icon_chip(s, Inches(8.42), py + Inches(0.09), glyph, color, d=0.4,
                  glyph_size=13)
        add_text(s, Inches(9.0), py, Inches(3.7), Inches(0.58),
                 [[{"t": label, "size": 13.5, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE)
        py += Inches(0.68)
    add_text(s, Inches(0.55), Inches(5.5), Inches(12.2), Inches(0.35),
             [[{"t": "ONE PLATFORM — FIVE INTEGRATED SYSTEMS", "size": 11,
                "color": MUTED, "bold": True, "spacing": 300}]])
    add_footer(s, n[0], TOTAL)

    # ========================================= 3 · SECTION 1 + ARCHITECTURE
    s = start("bg_architecture.png")
    add_text(s, Inches(0.55), Inches(0.9), Inches(3), Inches(1.4),
             [[{"t": "01", "size": 80, "color": BLUE, "bold": True}]])
    add_text(s, Inches(2.6), Inches(1.06), Inches(9.5), Inches(0.75),
             [[{"t": "System Architecture", "size": 40, "color": WHITE,
                "bold": True}]])
    add_text(s, Inches(2.64), Inches(1.86), Inches(9.5), Inches(0.4),
             [[{"t": "Seven integrated components working together",
                "size": 15, "color": MUTED}]])
    add_rect(s, Inches(2.66), Inches(1.78), Inches(1.1), Pt(3), GREEN)

    # architecture diagram: Laravel backend hub + six satellites
    hub_x, hub_y, hub_w, hub_h = Inches(5.29), Inches(4.0), Inches(2.75), Inches(1.0)
    sats = [
        ("Mobile App", "Rider & Coach", Inches(0.7), Inches(2.75), BLUE),
        ("Filament Admin", "Platform management", Inches(0.7), Inches(4.85), GREEN),
        ("n8n Workflows", "Scheduled automation", Inches(5.29), Inches(2.55), GREEN),
        ("AI Layer", "Gemini / LLMs", Inches(5.29), Inches(5.65), BLUE),
        ("Weather Service", "Open-Meteo", Inches(9.9), Inches(2.75), GREEN),
        ("Firebase FCM", "Push notifications", Inches(9.9), Inches(4.85), BLUE),
    ]
    for title, sub, sx, sy, color in sats:
        cn = s.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT,
            sx + Inches(1.375), sy + Inches(0.425),
            hub_x + Inches(1.375), hub_y + Inches(0.5))
        cn.line.color.rgb = LINE
        cn.line.width = Pt(1.4)
        cn.shadow.inherit = False
    for title, sub, sx, sy, color in sats:
        add_rect(s, sx, sy, Inches(2.75), Inches(0.85), PANEL, opacity=88,
                 line=color, line_w=1.2, round_=True, radius=0.14)
        add_text(s, sx + Inches(0.15), sy + Inches(0.12), Inches(2.45),
                 Inches(0.34),
                 [[{"t": title, "size": 14, "color": WHITE, "bold": True}]],
                 align=PP_ALIGN.CENTER)
        add_text(s, sx + Inches(0.15), sy + Inches(0.45), Inches(2.45),
                 Inches(0.3),
                 [[{"t": sub, "size": 10.5, "color": MUTED}]],
                 align=PP_ALIGN.CENTER)
    add_rect(s, hub_x, hub_y, hub_w, hub_h, BLUE_DEEP, opacity=92,
             line=BLUE, line_w=1.6, round_=True, radius=0.14)
    add_text(s, hub_x, hub_y + Inches(0.18), hub_w, Inches(0.4),
             [[{"t": "Laravel Backend", "size": 16, "color": WHITE,
                "bold": True}]], align=PP_ALIGN.CENTER)
    add_text(s, hub_x, hub_y + Inches(0.56), hub_w, Inches(0.3),
             [[{"t": "API & Business Logic", "size": 11, "color": MIST}]],
             align=PP_ALIGN.CENTER)
    add_footer(s, n[0], TOTAL)

    # ==================================================== 4 · MOBILE APP
    s = start("bg_mobile.png")
    add_header(s, "System Architecture", "Mobile Application — Rider & Coach",
               BLUE)
    add_text(s, Inches(0.55), Inches(1.85), Inches(6.6), Inches(1.0),
             [[{"t": "The mobile application is the rider's gateway to the "
                     "entire platform — everything a cyclist needs, in one "
                     "place.", "size": 15, "color": MIST}]],
             line_spacing=1.15)
    feats = [("⚑", "Browse & join rides", "Discover upcoming rides and join in one tap", BLUE),
             ("✎", "Manage ride requests", "Create and track private / group ride requests", GREEN),
             ("✉", "Receive notifications", "Push and in-app alerts before every ride", BLUE),
             ("↗", "Monitor performance", "Track riding stats and personal progress", GREEN),
             ("⬢", "Integrated online store", "Full access to the cycling e-commerce store", BLUE)]
    fx, fy = Inches(0.55), Inches(2.85)
    for i, (g, t, d, c) in enumerate(feats):
        col = i % 2
        row = i // 2
        x = fx + col * Inches(4.05)
        y = fy + row * Inches(1.28)
        add_rect(s, x, y, Inches(3.85), Inches(1.1), PANEL, opacity=74,
                 line=LINE, round_=True, radius=0.1)
        icon_chip(s, x + Inches(0.18), y + Inches(0.16), g, c, d=0.42)
        add_text(s, x + Inches(0.75), y + Inches(0.14), Inches(3.0),
                 Inches(0.32),
                 [[{"t": t, "size": 13.5, "color": WHITE, "bold": True}]])
        add_text(s, x + Inches(0.75), y + Inches(0.47), Inches(3.0),
                 Inches(0.55),
                 [[{"t": d, "size": 11, "color": MUTED}]], line_spacing=1.02)
    add_footer(s, n[0], TOTAL)

    # ================================================= 5 · LARAVEL BACKEND
    s = start("bg_backend.png")
    add_header(s, "System Architecture", "Laravel Backend — API & Business Logic",
               GREEN)
    add_text(s, Inches(0.55), Inches(1.82), Inches(11.5), Inches(0.45),
             [[{"t": "The backend is the core engine of Ride-ON-X, "
                     "responsible for:", "size": 15, "color": MIST}]])
    resp = [("⛨", "User authentication and authorization", BLUE),
            ("⚑", "Ride and user management", GREEN),
            ("⇄", "Join / cancel ride business rules", BLUE),
            ("⬢", "Shopping cart, wishlist, and order management", GREEN),
            ("✉", "Notification storage", BLUE),
            ("➤", "Sending push notifications through Firebase Cloud Messaging (FCM)", GREEN)]
    ry = Inches(2.5)
    for i, (g, t, c) in enumerate(resp):
        col = i % 2
        row = i // 2
        x = Inches(0.55) + col * Inches(6.2)
        y = ry + row * Inches(1.22)
        add_rect(s, x, y, Inches(6.0), Inches(1.02), PANEL, opacity=74,
                 line=LINE, round_=True, radius=0.1)
        icon_chip(s, x + Inches(0.18), y + Inches(0.28), g, c, d=0.44)
        add_text(s, x + Inches(0.8), y, Inches(5.05), Inches(1.02),
                 [[{"t": t, "size": 13, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)
    add_footer(s, n[0], TOTAL)

    # ================================================ 6 · FILAMENT ADMIN
    s = start("bg_admin.png")
    add_header(s, "System Architecture", "Filament Admin Panel", BLUE)
    add_text(s, Inches(0.55), Inches(1.82), Inches(11.8), Inches(0.45),
             [[{"t": "The administration dashboard enables administrators to "
                     "manage the entire platform, including:", "size": 15,
                "color": MIST}]])
    areas = [("⬢", "Products, categories, and brands", BLUE),
             ("%", "Coupons and promotions", GREEN),
             ("➤", "Orders, payments, and delivery status", BLUE),
             ("★", "Product reviews", GREEN),
             ("⚑", "Group ride requests", BLUE),
             ("▦", "Other platform content and resources", GREEN)]
    ry = Inches(2.5)
    for i, (g, t, c) in enumerate(areas):
        col = i % 3
        row = i // 3
        x = Inches(0.55) + col * Inches(4.15)
        y = ry + row * Inches(1.9)
        add_rect(s, x, y, Inches(3.95), Inches(1.7), PANEL, opacity=74,
                 line=LINE, round_=True, radius=0.08)
        add_rect(s, x, y, Inches(3.95), Inches(0.06), c)
        icon_chip(s, x + Inches(0.22), y + Inches(0.24), g, c, d=0.46)
        add_text(s, x + Inches(0.24), y + Inches(0.86), Inches(3.5),
                 Inches(0.75),
                 [[{"t": t, "size": 13.5, "color": WHITE, "bold": True}]],
                 line_spacing=1.08)
    add_footer(s, n[0], TOTAL)

    # ================================================== 7 · N8N WORKFLOWS
    s = start("bg_automation.png")
    add_header(s, "System Architecture", "Automation Workflows — n8n", GREEN)
    add_text(s, Inches(0.55), Inches(1.82), Inches(11.8), Inches(0.45),
             [[{"t": "Automated workflows execute scheduled tasks before "
                     "upcoming rides by:", "size": 15, "color": MIST}]])
    steps = [("Retrieving ride participants", "⚲", BLUE),
             ("Calling AI services", "✦", GREEN),
             ("Sending generated results to the backend for storage", "⇪", BLUE),
             ("Triggering notifications to users", "✉", GREEN)]
    sx = Inches(0.55)
    sw = Inches(2.86)
    for i, (t, g, c) in enumerate(steps):
        x = sx + i * Inches(3.12)
        add_rect(s, x, Inches(2.85), sw, Inches(2.35), PANEL, opacity=76,
                 line=LINE, round_=True, radius=0.07)
        add_rect(s, x, Inches(2.85), sw, Inches(0.06), c)
        add_text(s, x + Inches(0.22), Inches(3.08), Inches(1.0), Inches(0.55),
                 [[{"t": f"0{i + 1}", "size": 26, "color": c, "bold": True}]])
        icon_chip(s, x + sw - Inches(0.68), Inches(3.12), g, c, d=0.46)
        add_text(s, x + Inches(0.22), Inches(3.78), sw - Inches(0.44),
                 Inches(1.3),
                 [[{"t": t, "size": 13.5, "color": WHITE, "bold": True}]],
                 line_spacing=1.1)
        if i < 3:
            add_text(s, x + sw + Inches(0.0), Inches(3.7), Inches(0.3),
                     Inches(0.5), [[{"t": "›", "size": 26, "color": MUTED,
                                     "bold": True}]], align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.55), Inches(5.6), Inches(12.2), Inches(0.4),
             [[{"t": "SCHEDULED  ·  AUTOMATED  ·  ZERO MANUAL EFFORT",
                "size": 11, "color": MUTED, "bold": True, "spacing": 300}]])
    add_footer(s, n[0], TOTAL)

    # ======================================================== 8 · AI LAYER
    s = start("bg_ai.png")
    add_header(s, "System Architecture", "AI Layer — Gemini / Large Language Models",
               BLUE)
    add_text(s, Inches(0.55), Inches(1.82), Inches(11.8), Inches(0.5),
             [[{"t": "AI generates ", "size": 15, "color": MIST},
               {"t": "personalized Arabic recommendations", "size": 15,
                "color": WHITE, "bold": True},
               {"t": " before each ride, including:", "size": 15,
                "color": MIST}]])
    recs = [("✚", "Health Advice", "Personalized guidance based on each rider's profile", GREEN),
            ("☂", "Weather-Based Clothing", "What to wear for the forecast at ride time", BLUE),
            ("⛨", "Safety Guidance", "Practical precautions for a safer ride", GREEN)]
    for i, (g, t, d, c) in enumerate(recs):
        x = Inches(0.55) + i * Inches(4.15)
        add_rect(s, x, Inches(2.6), Inches(3.95), Inches(2.2), PANEL,
                 opacity=76, line=LINE, round_=True, radius=0.07)
        add_rect(s, x, Inches(2.6), Inches(3.95), Inches(0.06), c)
        icon_chip(s, x + Inches(0.24), Inches(2.88), g, c, d=0.5,
                  glyph_size=17)
        add_text(s, x + Inches(0.24), Inches(3.56), Inches(3.5), Inches(0.4),
                 [[{"t": t, "size": 15.5, "color": WHITE, "bold": True}]])
        add_text(s, x + Inches(0.24), Inches(3.98), Inches(3.5), Inches(0.7),
                 [[{"t": d, "size": 12, "color": MUTED}]], line_spacing=1.08)
    add_rect(s, Inches(0.55), Inches(5.15), Inches(12.23), Inches(0.85),
             PANEL_2, opacity=80, line=BLUE, line_w=1, round_=True,
             radius=0.16)
    add_text(s, Inches(0.9), Inches(5.15), Inches(11.6), Inches(0.85),
             [[{"t": "The generated recommendations are based on ", "size": 13.5,
                "color": MIST},
               {"t": "rider information", "size": 13.5, "color": GREEN, "bold": True},
               {"t": ",  ", "size": 13.5, "color": MIST},
               {"t": "ride details", "size": 13.5, "color": BLUE, "bold": True},
               {"t": ",  and  ", "size": 13.5, "color": MIST},
               {"t": "environmental conditions", "size": 13.5, "color": GREEN,
                "bold": True},
               {"t": ".", "size": 13.5, "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, n[0], TOTAL)

    # ================================================= 9 · WEATHER SERVICE
    s = start("bg_weather.png")
    add_header(s, "System Architecture", "Weather Service — Open-Meteo", GREEN)
    add_rect(s, Inches(0.55), Inches(2.0), Inches(6.6), Inches(3.2), PANEL,
             opacity=72, line=LINE, round_=True, radius=0.05)
    add_text(s, Inches(0.9), Inches(2.35), Inches(5.95), Inches(2.6),
             [[{"t": "The weather service retrieves forecasts using the "
                     "ride's ", "size": 16, "color": MIST},
               {"t": "starting coordinates", "size": 16, "color": BLUE,
                "bold": True},
               {"t": " and ", "size": 16, "color": MIST},
               {"t": "scheduled time", "size": 16, "color": GREEN,
                "bold": True},
               {"t": ", enabling personalized clothing and safety "
                     "recommendations.", "size": 16, "color": MIST}]],
             line_spacing=1.25)
    flow = [("⚲", "Ride starting coordinates", BLUE),
            ("◷", "Scheduled ride time", GREEN),
            ("☂", "Forecast retrieved for the exact place & moment", BLUE),
            ("✔", "Personalized clothing & safety recommendations", GREEN)]
    fy = Inches(2.0)
    for g, t, c in flow:
        add_rect(s, Inches(7.55), fy, Inches(5.2), Inches(0.68), PANEL,
                 opacity=74, line=LINE, round_=True, radius=0.14)
        icon_chip(s, Inches(7.72), fy + Inches(0.13), g, c, d=0.42)
        add_text(s, Inches(8.32), fy, Inches(4.3), Inches(0.68),
                 [[{"t": t, "size": 12.5, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE)
        fy += Inches(0.85)
    add_footer(s, n[0], TOTAL)

    # ========================================================== 10 · FCM
    s = start("bg_notifications.png")
    add_header(s, "System Architecture", "Firebase Cloud Messaging — FCM", BLUE)
    add_rect(s, Inches(0.55), Inches(2.0), Inches(12.23), Inches(1.3), PANEL,
             opacity=72, line=LINE, round_=True, radius=0.08)
    add_text(s, Inches(0.9), Inches(2.0), Inches(11.6), Inches(1.3),
             [[{"t": "FCM delivers push notifications to registered devices "
                     "while keeping the complete notification history "
                     "available inside the application ", "size": 16,
                "color": MIST},
               {"t": "(In-App Notifications)", "size": 16, "color": GREEN,
                "bold": True},
               {"t": ".", "size": 16, "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.2)
    card(s, Inches(0.55), Inches(3.65), Inches(5.95), Inches(2.5),
         "Push Notifications", [
             "Delivered instantly to registered devices",
             "Reaches riders even when the app is closed",
             "Sent by the Laravel backend & n8n workflows"],
         "➤", BLUE, item_size=13)
    card(s, Inches(6.83), Inches(3.65), Inches(5.95), Inches(2.5),
         "In-App Notification History", [
             "Complete notification history kept in the app",
             "Nothing is ever missed or lost",
             "Available even if push delivery is disabled"],
         "✉", GREEN, item_size=13)
    add_footer(s, n[0], TOTAL)

    # ============================================ 11 · SECTION 2 · RIDERS
    s = start("bg_riders.png")
    add_text(s, Inches(0.55), Inches(2.3), Inches(3), Inches(1.4),
             [[{"t": "02", "size": 80, "color": GREEN, "bold": True}]])
    add_text(s, Inches(2.6), Inches(2.46), Inches(9.5), Inches(0.75),
             [[{"t": "Rider Features", "size": 40, "color": WHITE,
                "bold": True}]])
    add_text(s, Inches(2.64), Inches(3.26), Inches(9.5), Inches(0.4),
             [[{"t": "Everything a cyclist needs — rides, profile, groups, "
                     "notifications, and a full store", "size": 15,
                "color": MUTED}]])
    add_rect(s, Inches(2.66), Inches(3.18), Inches(1.1), Pt(3), BLUE)
    tags = ["Ride Management", "User Profile", "Group Ride Requests",
            "Notifications", "E-Commerce Store"]
    tx = Inches(2.64)
    for i, t in enumerate(tags):
        w = Inches(0.34 + 0.113 * len(t))
        ch = add_rect(s, tx, Inches(4.05), w, Inches(0.42), PANEL, opacity=72,
                      line=GREEN if i % 2 == 0 else BLUE, line_w=1,
                      round_=True, radius=0.5)
        tf = ch.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = t
        _set_font(r, 11, WHITE, bold=True)
        tx += w + Inches(0.16)
    add_footer(s, n[0], TOTAL)

    # ============================================ 12 · RIDES + PROFILE
    s = start("bg_riders.png")
    add_header(s, "Rider Features", "Ride Management & User Profile", GREEN)
    card(s, Inches(0.55), Inches(1.95), Inches(6.6), Inches(4.55),
         "Ride Management", [
             "Browse available rides",
             "View ride details",
             "Join rides",
             "Cancel participation within the allowed timeframe",
             "View ride history and results",
             "Receive ride-related notifications"],
         "⚑", BLUE, item_size=14)
    card(s, Inches(7.45), Inches(1.95), Inches(5.33), Inches(2.6),
         "User Profile", [
             "View and update account information",
             "Manage health and fitness information (when applicable)"],
         "◉", GREEN, item_size=13.5)
    add_rect(s, Inches(7.45), Inches(4.8), Inches(5.33), Inches(1.7),
             PANEL_2, opacity=78, line=GREEN, line_w=1, round_=True,
             radius=0.1)
    add_text(s, Inches(7.8), Inches(4.8), Inches(4.7), Inches(1.7),
             [[{"t": "Fitness data feeds the AI layer", "size": 13.5,
                "color": GREEN, "bold": True}],
              [{"t": "Health & fitness details enable truly personalized "
                     "pre-ride recommendations.", "size": 12,
                "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=4)
    add_footer(s, n[0], TOTAL)

    # ================================== 13 · GROUP REQUESTS + NOTIFICATIONS
    s = start("bg_mobile.png")
    add_header(s, "Rider Features", "Group Ride Requests & Notifications", BLUE)
    card(s, Inches(0.55), Inches(1.95), Inches(5.95), Inches(3.35),
         "Group Ride Requests", [
             "Create private / group ride requests",
             "Track request status",
             "Edit requests while they remain pending"],
         "⚑", GREEN, item_size=14)
    labels = [("Pending", MUTED), ("Approved", GREEN), ("Rejected", BLUE)]
    lx = Inches(0.95)
    for t, c in labels:
        w = Inches(1.45)
        ch = add_rect(s, lx, Inches(4.45), w, Inches(0.46), PANEL_2,
                      opacity=85, line=c, line_w=1.2, round_=True, radius=0.5)
        tf = ch.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = t
        _set_font(r, 12, c if c != MUTED else MIST, bold=True)
        lx += w + Inches(0.3)
    card(s, Inches(6.83), Inches(1.95), Inches(5.95), Inches(3.35),
         "Notifications", [
             "Receive push notifications",
             "View notification list",
             "Read notification details inside the application"],
         "✉", BLUE, item_size=14)
    add_text(s, Inches(0.55), Inches(5.75), Inches(12.2), Inches(0.4),
             [[{"t": "REQUEST  →  REVIEW  →  RIDE TOGETHER", "size": 11,
                "color": MUTED, "bold": True, "spacing": 300}]])
    add_footer(s, n[0], TOTAL)

    # ================================================ 14 · E-COMMERCE
    s = start("bg_store.png")
    add_header(s, "Rider Features", "E-Commerce Store", GREEN)
    card(s, Inches(0.55), Inches(1.9), Inches(3.95), Inches(4.6),
         "Discover", [
             "Product catalog browsing",
             "Categories and brands",
             "Product details",
             "Customer reviews"],
         "⌕", BLUE, item_size=13)
    card(s, Inches(4.69), Inches(1.9), Inches(3.95), Inches(4.6),
         "Shop", [
             "Shopping cart management",
             "Quantity updates",
             "Stock validation",
             "Wishlist management",
             "Coupon application during checkout"],
         "⬢", GREEN, item_size=13)
    card(s, Inches(8.83), Inches(1.9), Inches(3.95), Inches(4.6),
         "Order & Review", [
             "Order creation",
             "Order tracking",
             "Order cancellation (according to business rules)",
             "Product review submission"],
         "➤", BLUE, item_size=13)
    add_footer(s, n[0], TOTAL)

    # ============================================== 15 · COACH FEATURES
    s = start("bg_fitness.png")
    add_text(s, Inches(0.55), Inches(0.55), Inches(3), Inches(1.2),
             [[{"t": "03", "size": 60, "color": BLUE, "bold": True}]])
    add_text(s, Inches(2.15), Inches(0.72), Inches(9.5), Inches(0.65),
             [[{"t": "Coach Features", "size": 34, "color": WHITE,
                "bold": True},
               {"t": "   (If Enabled)", "size": 18, "color": MUTED}]])
    add_rect(s, Inches(2.19), Inches(1.5), Inches(1.1), Pt(3), GREEN)
    add_text(s, Inches(0.55), Inches(1.95), Inches(11.5), Inches(0.45),
             [[{"t": "Coaches get a dedicated view of every ride they "
                     "supervise. Coaches can:", "size": 15, "color": MIST}]])
    coach = [("⛨", "Sign in securely", BLUE),
             ("⚑", "View assigned rides", GREEN),
             ("⚲", "Monitor rider GPS locations", BLUE),
             ("✔", "Track attendance", GREEN),
             ("⚠", "Handle ride exceptions", BLUE),
             ("✉", "Receive ride notifications", GREEN)]
    ry = Inches(2.65)
    for i, (g, t, c) in enumerate(coach):
        col = i % 3
        row = i // 3
        x = Inches(0.55) + col * Inches(4.15)
        y = ry + row * Inches(1.85)
        add_rect(s, x, y, Inches(3.95), Inches(1.65), PANEL, opacity=74,
                 line=LINE, round_=True, radius=0.08)
        add_rect(s, x, y, Inches(3.95), Inches(0.06), c)
        icon_chip(s, x + Inches(0.22), y + Inches(0.24), g, c, d=0.46)
        add_text(s, x + Inches(0.24), y + Inches(0.85), Inches(3.5),
                 Inches(0.7),
                 [[{"t": t, "size": 14, "color": WHITE, "bold": True}]],
                 line_spacing=1.05)
    add_footer(s, n[0], TOTAL)

    # ======================================= 16 · SECTION 4 · ADMIN
    s = start("bg_admin.png")
    add_text(s, Inches(0.55), Inches(2.3), Inches(3), Inches(1.4),
             [[{"t": "04", "size": 80, "color": BLUE, "bold": True}]])
    add_text(s, Inches(2.6), Inches(2.46), Inches(10.2), Inches(0.75),
             [[{"t": "Administration Features", "size": 40, "color": WHITE,
                "bold": True},
               {"t": "  — Filament", "size": 24, "color": MUTED}]])
    add_text(s, Inches(2.64), Inches(3.26), Inches(9.5), Inches(0.4),
             [[{"t": "Full control of the platform from a single dashboard",
                "size": 15, "color": MUTED}]])
    add_rect(s, Inches(2.66), Inches(3.18), Inches(1.1), Pt(3), GREEN)
    tags = ["Store Management", "Coupons", "Orders", "Product Reviews",
            "Group Ride Requests", "Platform Content"]
    tx = Inches(2.64)
    ty2 = Inches(4.05)
    for i, t in enumerate(tags):
        w = Inches(0.34 + 0.113 * len(t))
        if tx + w > Inches(12.7):
            tx = Inches(2.64)
            ty2 += Inches(0.56)
        ch = add_rect(s, tx, ty2, w, Inches(0.42), PANEL, opacity=72,
                      line=BLUE if i % 2 == 0 else GREEN, line_w=1,
                      round_=True, radius=0.5)
        tf = ch.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = t
        _set_font(r, 11, WHITE, bold=True)
        tx += w + Inches(0.16)
    add_footer(s, n[0], TOTAL)

    # ======================================= 17 · STORE MGMT + COUPONS
    s = start("bg_store.png")
    add_header(s, "Administration — Filament", "Store & Coupon Management",
               BLUE)
    card(s, Inches(0.55), Inches(1.95), Inches(5.95), Inches(4.55),
         "Store Management", [
             "Products",
             "Categories",
             "Brands",
             "Product activation / deactivation",
             "Product editing",
             "Product deletion"],
         "⬢", BLUE, item_size=13.5)
    card(s, Inches(6.83), Inches(1.95), Inches(5.95), Inches(4.55),
         "Coupon Management", [
             "Percentage discounts",
             "Fixed amount discounts",
             "Validity periods",
             "Usage limits"],
         "%", GREEN, item_size=13.5,
         note="Flexible promotions that drive store engagement.")
    add_footer(s, n[0], TOTAL)

    # ======================================= 18 · ORDERS + REVIEWS
    s = start("bg_admin.png")
    add_header(s, "Administration — Filament", "Order Management & Product Reviews",
               GREEN)
    card(s, Inches(0.55), Inches(1.95), Inches(5.95), Inches(4.55),
         "Order Management — administrators can update", [
             "Order status",
             "Payment status",
             "Delivery status",
             "Delivery dates",
             "Internal administrative notes"],
         "➤", BLUE, item_size=13.5, title_size=13.5,
         note="Order items and totals remain read-only — protecting order integrity.")
    card(s, Inches(6.83), Inches(1.95), Inches(5.95), Inches(4.55),
         "Product Reviews — administrators can", [
             "Approve reviews",
             "Hide reviews",
             "Delete reviews"],
         "★", GREEN, item_size=13.5, title_size=13.5,
         note="Moderation keeps store feedback trustworthy and clean.")
    add_footer(s, n[0], TOTAL)

    # ================================ 19 · GROUP REQUESTS + CONTENT (ADMIN)
    s = start("bg_architecture.png")
    add_header(s, "Administration — Filament",
               "Group Ride Requests & Platform Content", BLUE)
    card(s, Inches(0.55), Inches(1.95), Inches(5.95), Inches(4.55),
         "Group Ride Requests", [
             "View submitted requests",
             "Review request details",
             "Approve or reject requests",
             "Add administrative notes",
             "Prevent duplicate processing of completed requests"],
         "⚑", GREEN, item_size=13.5)
    card(s, Inches(6.83), Inches(1.95), Inches(5.95), Inches(4.55),
         "Platform Content Management", [
             "Rides",
             "Participants",
             "Events",
             "Coaches",
             "Memories",
             "Fitness records",
             "Other platform resources"],
         "▦", BLUE, item_size=13)
    add_footer(s, n[0], TOTAL)

    # ==================================== 20 · SECTION 5 · AUTOMATION & AI
    s = start("bg_automation.png")
    add_text(s, Inches(0.55), Inches(2.1), Inches(3), Inches(1.4),
             [[{"t": "05", "size": 80, "color": GREEN, "bold": True}]])
    add_text(s, Inches(2.6), Inches(2.26), Inches(10.3), Inches(0.75),
             [[{"t": "Automation & Artificial Intelligence", "size": 38,
                "color": WHITE, "bold": True}]])
    add_rect(s, Inches(2.66), Inches(3.05), Inches(1.1), Pt(3), BLUE)
    add_rect(s, Inches(2.6), Inches(3.5), Inches(9.2), Inches(0.9), PANEL,
             opacity=74, line=LINE, round_=True, radius=0.12)
    add_text(s, Inches(2.95), Inches(3.5), Inches(8.6), Inches(0.9),
             [[{"t": "Before each scheduled ride, ", "size": 16,
                "color": MIST},
               {"t": "n8n automatically executes predefined workflows",
                "size": 16, "color": GREEN, "bold": True},
               {"t": ".", "size": 16, "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, Inches(2.64), Inches(4.75), Inches(9.5), Inches(0.4),
             [[{"t": "TWO INTELLIGENT WORKFLOWS  ·  HEALTH TIPS  ·  WEATHER & "
                     "CLOTHING", "size": 11, "color": MUTED, "bold": True,
                "spacing": 280}]])
    add_footer(s, n[0], TOTAL)

    # ============================================ 21 · HEALTH TIP WORKFLOW
    s = start("bg_fitness.png")
    add_header(s, "Automation & AI", "Health Tip Workflow", GREEN)
    add_rect(s, Inches(0.55), Inches(1.9), Inches(6.35), Inches(4.75), PANEL,
             opacity=74, line=LINE, round_=True, radius=0.05)
    hsteps = ["Retrieves participants of upcoming rides",
              "Reads ride information",
              "Retrieves rider fitness profiles (if available)",
              "Generates personalized health advice in Arabic using AI",
              "Sends the generated recommendation to the backend"]
    hy = Inches(2.14)
    for i, t in enumerate(hsteps):
        step_row(s, Inches(0.85), hy, Inches(5.9), i + 1, t,
                 GREEN if i % 2 == 0 else BLUE, size=13.5)
        hy += Inches(0.88)
    add_rect(s, Inches(7.2), Inches(1.9), Inches(5.58), Inches(4.75), PANEL,
             opacity=74, line=LINE, round_=True, radius=0.05)
    tail = [("✉", "Stored as a  pre_ride_health_tip  notification", GREEN),
            ("➤", "Push notifications sent through FCM (if enabled)", BLUE),
            ("⛒", "Prevents duplicate notifications within a configured "
                  "time window", GREEN)]
    ty = Inches(2.25)
    for g, t, c in tail:
        icon_chip(s, Inches(7.5), ty, g, c, d=0.46)
        add_text(s, Inches(8.15), ty - Inches(0.06), Inches(4.4),
                 Inches(0.85),
                 [[{"t": t, "size": 13.5, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)
        ty += Inches(1.0)
    add_rect(s, Inches(7.5), Inches(5.3), Inches(4.98), Inches(1.0), PANEL_2,
             opacity=82, line=GREEN, line_w=1, round_=True, radius=0.12)
    add_text(s, Inches(7.8), Inches(5.3), Inches(4.4), Inches(1.0),
             [[{"t": "Personalized  ·  In Arabic  ·  Fully automated",
                "size": 12.5, "color": GREEN, "bold": True}]],
             anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, n[0], TOTAL)

    # ==================================== 22 · WEATHER & CLOTHING WORKFLOW
    s = start("bg_weather.png")
    add_header(s, "Automation & AI", "Weather & Clothing Workflow", BLUE)
    add_rect(s, Inches(0.55), Inches(1.9), Inches(6.35), Inches(4.75), PANEL,
             opacity=74, line=LINE, round_=True, radius=0.05)
    wsteps = ["Retrieves ride information and participants",
              "Obtains ride coordinates and start time",
              "Requests weather forecasts",
              "Generates an AI summary (see right)",
              "Sends the generated advice to the backend"]
    wy = Inches(2.14)
    for i, t in enumerate(wsteps):
        step_row(s, Inches(0.85), wy, Inches(5.9), i + 1, t,
                 BLUE if i % 2 == 0 else GREEN, size=13.5)
        wy += Inches(0.88)
    add_rect(s, Inches(7.2), Inches(1.9), Inches(5.58), Inches(2.5), PANEL,
             opacity=76, line=BLUE, line_w=1, round_=True, radius=0.07)
    add_text(s, Inches(7.5), Inches(2.1), Inches(5.0), Inches(0.4),
             [[{"t": "AI SUMMARY INCLUDES", "size": 11.5, "color": BLUE,
                "bold": True, "spacing": 260}]])
    ai_items = [("☂", "Weather conditions", BLUE),
                ("⛊", "Recommended clothing", GREEN),
                ("⚠", "Safety precautions", BLUE)]
    ay = Inches(2.55)
    for g, t, c in ai_items:
        icon_chip(s, Inches(7.5), ay, g, c, d=0.4, glyph_size=13)
        add_text(s, Inches(8.08), ay, Inches(4.4), Inches(0.4),
                 [[{"t": t, "size": 13.5, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE)
        ay += Inches(0.58)
    tail = [("✉", "Stored as a  pre_ride_weather  notification", GREEN),
            ("➤", "Optionally sends a push notification through FCM", BLUE)]
    ty = Inches(4.62)
    for g, t, c in tail:
        icon_chip(s, Inches(7.5), ty, g, c, d=0.4, glyph_size=13)
        add_text(s, Inches(8.08), ty - Inches(0.02), Inches(4.6),
                 Inches(0.46),
                 [[{"t": t, "size": 12.5, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE)
        ty += Inches(0.58)
    add_rect(s, Inches(7.2), Inches(5.85), Inches(5.58), Inches(0.8),
             PANEL_2, opacity=84, line=GREEN, line_w=1, round_=True,
             radius=0.14)
    add_text(s, Inches(7.48), Inches(5.85), Inches(5.05), Inches(0.8),
             [[{"t": "Even when push notifications are disabled, all "
                     "generated notifications remain accessible inside the "
                     "application.", "size": 11.5, "color": MIST,
                "italic": True}]],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)
    add_footer(s, n[0], TOTAL)

    # ============================================ 23 · ROAD SAFETY (LSTM)
    s = start("bg_road_safety.png")
    add_text(s, Inches(0.55), Inches(0.42), Inches(10), Inches(0.32),
             [[{"t": "SECTION 06", "size": 12, "color": GREEN, "bold": True,
                "spacing": 340}]])
    add_text(s, Inches(0.55), Inches(0.74), Inches(12.2), Inches(0.9),
             [[{"t": "Road Safety & Road Condition Analysis", "size": 29,
                "color": WHITE, "bold": True},
               {"t": "   (If Included)", "size": 16, "color": MUTED}]])
    add_rect(s, Inches(0.58), Inches(1.42), Inches(0.85), Pt(3), GREEN)
    add_rect(s, Inches(1.52), Inches(1.42), Inches(0.28), Pt(3), BLUE)
    add_text(s, Inches(0.55), Inches(1.62), Inches(12.2), Inches(0.4),
             [[{"t": "The platform supports intelligent road monitoring "
                     "through smartphone sensors.", "size": 14,
                "color": MIST}]])
    card(s, Inches(0.55), Inches(2.2), Inches(3.95), Inches(3.2),
         "Road Tracking Mode", [
             "GPS location",
             "Accelerometer data",
             "Gyroscope data"],
         "⚲", BLUE, item_size=13,
         note="The collected information is transmitted to the backend.")
    card(s, Inches(4.69), Inches(2.2), Inches(3.95), Inches(3.2),
         "LSTM Deep Learning Model", [
             "Normal road",
             "Pothole",
             "Speed bump"],
         "✦", GREEN, item_size=13,
         note="A deep learning model classifies road conditions into "
              "these categories.")
    card(s, Inches(8.83), Inches(2.2), Inches(3.95), Inches(3.2),
         "When an Obstacle Is Detected", [
             "Its location is stored in the database",
             "It may be displayed on the map",
             "It can be used for future safety alerts"],
         "⚠", BLUE, item_size=12.5)
    add_rect(s, Inches(0.55), Inches(5.65), Inches(12.23), Inches(0.95),
             PANEL_2, opacity=84, line=GREEN, line_w=1.2, round_=True,
             radius=0.12)
    icon_chip(s, Inches(0.85), Inches(5.9), "⚠", GREEN, d=0.44)
    add_text(s, Inches(1.55), Inches(5.65), Inches(11.0), Inches(0.95),
             [[{"t": "Proximity warning:  ", "size": 14, "color": GREEN,
                "bold": True},
               {"t": "if a rider approaches an obstacle within a configurable "
                     "distance (e.g., 5 meters), the application can issue a "
                     "warning notification.", "size": 14, "color": MIST}]],
             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.1)
    add_footer(s, n[0], TOTAL)

    # ============================================== 24 · EXPECTED OUTCOMES
    s = start("bg_outcomes.png")
    add_text(s, Inches(0.55), Inches(0.42), Inches(10), Inches(0.32),
             [[{"t": "SECTION 07", "size": 12, "color": BLUE, "bold": True,
                "spacing": 340}]])
    add_text(s, Inches(0.55), Inches(0.74), Inches(12.2), Inches(0.8),
             [[{"t": "Expected Project Outcomes", "size": 31, "color": WHITE,
                "bold": True}]])
    add_rect(s, Inches(0.58), Inches(1.46), Inches(0.85), Pt(3), BLUE)
    add_rect(s, Inches(1.52), Inches(1.46), Inches(0.28), Pt(3), GREEN)
    outcomes = [
        ("⚑", "Organized Cycling Experience",
         "A fully organized cycling experience with rides, events, groups, "
         "and performance tracking.", BLUE),
        ("⬢", "Complete E-Commerce Experience",
         "From browsing products to placing orders and submitting reviews.",
         GREEN),
        ("✦", "Intelligent Pre-Ride Communication",
         "Powered by AI — health, weather, clothing, and safety "
         "recommendations.", BLUE),
        ("✉", "Reliable Notifications",
         "Through both in-app storage and Firebase Cloud Messaging.", GREEN),
        ("▦", "Efficient Platform Management",
         "Filament Admin Panel: products, orders, reviews, coupons, group "
         "ride requests, and platform content management.", BLUE),
    ]
    oy = Inches(1.9)
    for g, t, d, c in outcomes:
        add_rect(s, Inches(0.55), oy, Inches(12.23), Inches(0.85), PANEL,
                 opacity=74, line=LINE, round_=True, radius=0.1)
        add_rect(s, Inches(0.55), oy, Inches(0.055), Inches(0.85), c)
        icon_chip(s, Inches(0.78), oy + Inches(0.2), g, c, d=0.44)
        add_text(s, Inches(1.45), oy + Inches(0.1), Inches(4.15),
                 Inches(0.65),
                 [[{"t": t, "size": 14, "color": WHITE, "bold": True}]],
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)
        add_text(s, Inches(5.7), oy, Inches(6.95), Inches(0.85),
                 [[{"t": d, "size": 12, "color": MIST}]],
                 anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)
        oy += Inches(0.97)
    add_footer(s, n[0], TOTAL)

    # ==================================================== 25 · THANK YOU
    s = start("bg_hero.png")
    add_rect(s, Inches(0.55), Inches(2.6), Inches(0.62), Pt(3.2), GREEN)
    add_rect(s, Inches(1.26), Inches(2.6), Inches(0.2), Pt(3.2), BLUE)
    add_text(s, Inches(0.55), Inches(2.85), Inches(11.5), Inches(1.2),
             [[{"t": "Thank You", "size": 54, "color": WHITE, "bold": True}]])
    add_text(s, Inches(0.55), Inches(4.05), Inches(10.5), Inches(0.5),
             [[{"t": "Questions & Discussion", "size": 20, "color": MIST}]])
    add_text(s, Inches(0.55), Inches(4.75), Inches(11.5), Inches(0.5),
             [[{"t": "Ride-", "size": 16, "color": WHITE, "bold": True},
               {"t": "ON", "size": 16, "color": BLUE, "bold": True},
               {"t": "-X", "size": 16, "color": GREEN, "bold": True},
               {"t": "  —  Smart rides, safer roads, connected riders.",
                "size": 16, "color": MUTED}]])
    add_footer(s, n[0], TOTAL)

    prs.save(OUT_PPTX)
    print(f"Saved {OUT_PPTX} with {len(prs.slides.__iter__.__self__._sldIdLst)} slides")


if __name__ == "__main__":
    prepare_backgrounds()
    build()

#!/usr/bin/env python3
"""
Ride-ON-X — Presentation builder.

Generates a modern, dark-themed PowerPoint (technology + cycling) with
full-screen topic-matched background images, dark gradient overlays for
readability, accent colors, translucent cards, icon-style bullets, and
diagrams/infographics.

Run:  python3 build_presentation.py
"""

import os
from PIL import Image

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets")
PROC = os.path.join(HERE, "assets", "processed")
os.makedirs(PROC, exist_ok=True)
OUT = os.path.join(HERE, "Ride-ON-X_Presentation.pptx")

# --------------------------------------------------------------------------- #
# Palette
# --------------------------------------------------------------------------- #
INK        = RGBColor(0x0A, 0x0E, 0x14)   # near black
PANEL      = RGBColor(0x11, 0x16, 0x1F)   # dark gray panel
WHITE      = RGBColor(0xF4, 0xF7, 0xFB)
MUTED      = RGBColor(0xB7, 0xC2, 0xD0)   # muted light gray
SOFT       = RGBColor(0x8A, 0x97, 0xA8)   # softer gray
BLUE       = RGBColor(0x2E, 0x9B, 0xF0)   # tech blue
BLUE_DK    = RGBColor(0x18, 0x5A, 0x9E)
GREEN      = RGBColor(0x2E, 0xD1, 0x8C)   # cycling green
GREEN_DK   = RGBColor(0x1E, 0x8F, 0x5F)

FONT_TITLE = "Segoe UI Semibold"
FONT_BLACK = "Segoe UI Black"
FONT_BODY  = "Segoe UI"
FONT_LIGHT = "Segoe UI Light"

EMU_IN = 914400
SW, SH = 13.333, 7.5  # slide size in inches

# --------------------------------------------------------------------------- #
# Background processing (cover-crop to 16:9 + baked dark gradient overlays)
# --------------------------------------------------------------------------- #
def _vgrad(size, a_top, a_bottom):
    w, h = size
    col = Image.new("L", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col.putpixel((0, y), int(a_top + (a_bottom - a_top) * t))
    return col.resize((w, h))


def _hgrad(size, a_left, a_right):
    w, h = size
    row = Image.new("L", (w, 1))
    for x in range(w):
        t = x / max(1, w - 1)
        row.putpixel((x, 0), int(a_left + (a_right - a_left) * t))
    return row.resize((w, h))


def process_bg(name, focus="left"):
    src = os.path.join(SRC, name)
    dst = os.path.join(PROC, name)
    W, H = 1920, 1080
    im = Image.open(src).convert("RGB")
    # cover-crop to 16:9
    sw, sh = im.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - W) // 2
    t = (nh - H) // 2
    im = im.crop((l, t, l + W, t + H)).convert("RGBA")

    black = (5, 8, 13)
    # uniform darken
    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), black + (105,)))
    # side gradient (darker where the text sits)
    if focus == "left":
        alpha = _hgrad((W, H), 165, 20)
    elif focus == "right":
        alpha = _hgrad((W, H), 20, 165)
    else:  # center / cover
        alpha = Image.new("L", (W, H), 70)
    side = Image.new("RGBA", (W, H), black + (0,))
    side.putalpha(alpha)
    im = Image.alpha_composite(im, side)
    # bottom gradient for footer legibility
    bottom = Image.new("RGBA", (W, H), black + (0,))
    bottom.putalpha(_vgrad((W, H), 0, 150))
    im = Image.alpha_composite(im, bottom)
    # top subtle gradient for kicker/title
    top = Image.new("RGBA", (W, H), black + (0,))
    top.putalpha(_vgrad((W, H), 120, 0))
    im = Image.alpha_composite(im, top)

    im.convert("RGB").save(dst, "PNG")
    return dst


# --------------------------------------------------------------------------- #
# Low-level helpers
# --------------------------------------------------------------------------- #
def set_alpha(shape, pct):
    """Set solid-fill transparency (pct = opacity %, 0..100)."""
    sp = shape.fill._xPr.find(qn("a:solidFill"))
    srgb = sp.find(qn("a:srgbClr"))
    a = srgb.makeelement(qn("a:alpha"), {"val": str(int(pct * 1000))})
    srgb.append(a)


def no_line(shape):
    shape.line.fill.background()


def add_bg(slide, img):
    slide.shapes.add_picture(img, 0, 0, Inches(SW), Inches(SH))


def rect(slide, x, y, w, h, color, alpha=None, shape=MSO_SHAPE.RECTANGLE,
         line=None, line_w=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    if alpha is not None:
        set_alpha(s, alpha)
    if line is None:
        no_line(s)
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w or 1)
    s.shadow.inherit = False
    return s


def grad_bar(slide, x, y, w, h, c1, c2, angle=0):
    """A rectangle with a 2-stop linear gradient."""
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                               Inches(w), Inches(h))
    no_line(s)
    s.shadow.inherit = False
    # build gradient fill xml
    spPr = s.fill._xPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:blipFill",
                "a:pattFill", "a:grpFill"):
        e = spPr.find(qn(tag))
        if e is not None:
            spPr.remove(e)
    grad = spPr.makeelement(qn("a:gradFill"), {})
    lst = grad.makeelement(qn("a:gsLst"), {})
    for pos, col in ((0, c1), (100000, c2)):
        gs = grad.makeelement(qn("a:gs"), {"pos": str(pos)})
        clr = grad.makeelement(qn("a:srgbClr"),
                               {"val": "%02X%02X%02X" % (col[0], col[1], col[2])})
        gs.append(clr)
        lst.append(gs)
    grad.append(lst)
    lin = grad.makeelement(qn("a:lin"),
                           {"ang": str(int(angle * 60000)), "scaled": "1"})
    grad.append(lin)
    # insert gradient before line props
    ln = spPr.find(qn("a:ln"))
    if ln is not None:
        ln.addprevious(grad)
    else:
        spPr.append(grad)
    return s


def txt(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
        space_after=None, line_spacing=None, wrap=True):
    """runs: list of (text, size, color, font, bold) OR list of paragraphs
    (each paragraph = list of runs)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    # normalize -> list of paragraphs
    if runs and isinstance(runs[0], tuple):
        paragraphs = [runs]
    else:
        paragraphs = runs

    for i, para in enumerate(paragraphs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if space_after is not None:
            p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        if line_spacing is not None:
            p.line_spacing = line_spacing
        for (t, size, color, font, bold) in para:
            r = p.add_run()
            r.text = t
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.name = font
            r.font.bold = bold
    return tb


def R(t, size, color, font=FONT_BODY, bold=False):
    return (t, size, color, font, bold)


# --------------------------------------------------------------------------- #
# Reusable slide components
# --------------------------------------------------------------------------- #
MX = 0.92  # left margin


def kicker_title(slide, kicker, title, title_size=40, accent=BLUE,
                 top=0.72, sub=None):
    # accent kicker bar
    grad_bar(slide, MX, top + 0.02, 0.42, 0.28, (GREEN[0], GREEN[1], GREEN[2]),
             (BLUE[0], BLUE[1], BLUE[2]), angle=0)
    txt(slide, MX + 0.58, top - 0.01, 9.5, 0.4,
        [R(kicker.upper(), 13, accent, FONT_TITLE, True)])
    txt(slide, MX, top + 0.34, 11.6, 1.1,
        [R(title, title_size, WHITE, FONT_TITLE, True)])
    # underline accent
    grad_bar(slide, MX + 0.02, top + 0.42 + title_size / 62.0, 2.15, 0.055,
             (BLUE[0], BLUE[1], BLUE[2]), (GREEN[0], GREEN[1], GREEN[2]))
    if sub:
        txt(slide, MX, top + 0.44 + title_size / 62.0, 11.4, 0.6,
            [R(sub, 15, MUTED, FONT_LIGHT)])


def footer(slide, idx):
    grad_bar(slide, MX, 6.92, 2.2, 0.02,
             (BLUE[0], BLUE[1], BLUE[2]), (INK[0], INK[1], INK[2]))
    txt(slide, MX, 6.98, 6, 0.3,
        [R("RIDE-ON-X", 10, MUTED, FONT_TITLE, True),
         R("   ·   AI-Powered Cycling Platform", 10, SOFT, FONT_LIGHT)])
    txt(slide, SW - 2.4, 6.98, 1.5, 0.3,
        [R(f"{idx:02d}", 10, GREEN, FONT_TITLE, True),
         R(" / 24", 10, SOFT, FONT_LIGHT)],
        align=PP_ALIGN.RIGHT)


def bullets(slide, items, x, y, w, gap=0.06, size=16, mk=GREEN,
            title=None, title_color=BLUE, line_h=None):
    cy = y
    if title:
        txt(slide, x, cy, w, 0.4, [R(title, 15, title_color, FONT_TITLE, True)])
        cy += 0.46
    for it in items:
        # marker
        m = rect(slide, x + 0.02, cy + 0.11, 0.14, 0.14, mk,
                 shape=MSO_SHAPE.OVAL)
        # text
        est_lines = max(1, int(len(it) / (w * 8.6)) + 1)
        h = 0.30 * est_lines
        tb = txt(slide, x + 0.34, cy - 0.02, w - 0.34, h + 0.1,
                 [R(it, size, MUTED, FONT_BODY)], line_spacing=1.0)
        cy += (line_h or (h + gap))
    return cy


def card_panel(slide, x, y, w, h, alpha=32, color=PANEL, accent=None):
    c = rect(slide, x, y, w, h, color, alpha=alpha,
             shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        c.adjustments[0] = 0.045
    except Exception:
        pass
    if accent:
        grad_bar(slide, x, y, w, 0.06, (accent[0], accent[1], accent[2]),
                 (INK[0], INK[1], INK[2]))
    return c


# --------------------------------------------------------------------------- #
# Build presentation
# --------------------------------------------------------------------------- #
prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


def new_slide(bg_name, focus="left"):
    slide = prs.slides.add_slide(BLANK)
    add_bg(slide, process_bg(bg_name, focus))
    return slide


# ---- Slide 1 : Title ------------------------------------------------------ #
s = new_slide("bg_hero.png", focus="left")
grad_bar(s, MX, 2.35, 0.5, 0.9, (GREEN[0], GREEN[1], GREEN[2]),
         (BLUE[0], BLUE[1], BLUE[2]))
txt(s, MX + 0.7, 2.28, 10, 0.5,
    [R("GRADUATION PROJECT  ·  SMART CYCLING PLATFORM", 14, BLUE,
       FONT_TITLE, True)])
txt(s, MX + 0.62, 2.72, 11, 1.7,
    [R("Ride-ON-X", 88, WHITE, FONT_BLACK, True)])
txt(s, MX + 0.7, 4.45, 11, 0.7,
    [R("A Comprehensive AI-Powered Cycling Platform", 26, WHITE,
       FONT_LIGHT)])
# tech chips
chips = ["Mobile App", "Laravel Backend", "Filament Admin",
         "n8n Automation", "AI Services"]
cx = MX + 0.7
for c in chips:
    w = 0.34 + len(c) * 0.098
    card = rect(s, cx, 5.35, w, 0.42, PANEL, alpha=55,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        card.adjustments[0] = 0.5
    except Exception:
        pass
    rect(s, cx + 0.16, 5.51, 0.1, 0.1, GREEN, shape=MSO_SHAPE.OVAL)
    txt(s, cx + 0.34, 5.42, w, 0.3, [R(c, 12, WHITE, FONT_BODY)],
        anchor=MSO_ANCHOR.MIDDLE)
    cx += w + 0.18
footer(s, 1)

# ---- Slide 2 : Overview --------------------------------------------------- #
s = new_slide("bg_overview.png", focus="left")
kicker_title(s, "Introduction", "Project Overview", accent=GREEN)
txt(s, MX, 2.35, 7.4, 1.4,
    [R("Ride-ON-X is a comprehensive cycling platform consisting of a "
       "mobile application, Laravel backend, Filament admin panel, n8n "
       "automation workflows, and AI-powered services.", 16, MUTED,
       FONT_BODY)], line_spacing=1.15)
txt(s, MX, 3.75, 7.4, 0.4,
    [R("The platform is designed to enhance the cycling experience by:",
       15, WHITE, FONT_TITLE, True)])
bullets(s, [
    "Managing rides and events",
    "Tracking rider performance",
    "Improving safety",
    "Providing an integrated e-commerce store",
    "Delivering intelligent pre-ride notifications",
], MX, 4.22, 7.3, gap=0.1)
footer(s, 2)

# ---- Slide 3 : System Architecture (diagram) ------------------------------ #
s = new_slide("bg_architecture.png", focus="cover")
kicker_title(s, "Section 1", "System Architecture", accent=BLUE)

def arch_node(x, y, w, h, title, accent):
    card_panel(s, x, y, w, h, alpha=60, color=PANEL, accent=accent)
    txt(s, x + 0.16, y + 0.14, w - 0.3, h - 0.2,
        [R(title, 12.5, WHITE, FONT_TITLE, True)],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.98)

nb_w, nb_h = 2.85, 0.82
# center backend
arch_node(5.24, 3.05, nb_w, nb_h, "Laravel Backend\n(API & Business Logic)", BLUE)
# top mobile
arch_node(5.24, 1.55, nb_w, nb_h, "Mobile Application\n(Rider & Coach)", GREEN)
# left filament
arch_node(1.5, 3.05, 3.0, nb_h, "Filament Admin Panel", BLUE)
# right FCM
arch_node(9.05, 3.05, 2.85, nb_h, "Firebase Cloud\nMessaging (FCM)", GREEN)
# bottom row
arch_node(1.5, 4.6, 2.6, nb_h, "n8n Automation\nWorkflows", GREEN)
arch_node(4.35, 4.6, 2.6, nb_h, "AI Layer\n(Gemini / LLM)", BLUE)
arch_node(7.2, 4.6, 2.6, nb_h, "Weather Service\n(Open-Meteo)", GREEN)

def connect(x1, y1, x2, y2, color):
    ln = s.shapes.add_connector(2, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = color
    ln.line.width = Pt(2.1)
    ln.shadow.inherit = False

# mobile <-> backend
connect(6.66, 2.37, 6.66, 3.05, BLUE)
# backend <-> filament
connect(4.5, 3.46, 5.24, 3.46, BLUE)
# backend <-> fcm
connect(8.09, 3.46, 9.05, 3.46, GREEN)
# backend <-> n8n / ai / weather
connect(5.65, 3.87, 2.8, 4.6, GREEN)
connect(6.66, 3.87, 5.65, 4.6, BLUE)
connect(7.67, 3.87, 8.5, 4.6, GREEN)
txt(s, MX, 6.35, 11.5, 0.4,
    [R("End-to-end flow: the mobile app talks to the Laravel backend, which "
       "coordinates admin, automation, AI, weather and push notifications.",
       12.5, SOFT, FONT_LIGHT)])
footer(s, 3)

# ---- Slide 4 : Mobile Application ---------------------------------------- #
s = new_slide("bg_mobile.png", focus="left")
kicker_title(s, "Architecture · Component", "Mobile Application", accent=GREEN)
txt(s, MX, 2.4, 7.2, 0.8,
    [R("Rider & Coach — the application allows users to browse and join "
       "rides, manage ride requests, receive notifications, monitor "
       "performance, and access the integrated online store.", 16, MUTED,
       FONT_BODY)], line_spacing=1.15)
bullets(s, [
    "Browse and join rides",
    "Manage ride requests",
    "Receive notifications",
    "Monitor performance",
    "Access the integrated online store",
], MX, 3.75, 7.2, gap=0.11)
footer(s, 4)

# ---- Slide 5 : Laravel Backend ------------------------------------------- #
s = new_slide("bg_backend.png", focus="left")
kicker_title(s, "Architecture · Component", "Laravel Backend", accent=BLUE)
txt(s, MX, 2.4, 7.2, 0.4,
    [R("API & Business Logic — the backend is responsible for:", 16, WHITE,
       FONT_TITLE, True)])
bullets(s, [
    "User authentication and authorization",
    "Ride and user management",
    "Join / cancel ride business rules",
    "Shopping cart, wishlist, and order management",
    "Notification storage",
    "Sending push notifications through Firebase Cloud Messaging (FCM)",
], MX, 2.95, 7.4, gap=0.11)
footer(s, 5)

# ---- Slide 6 : Filament Admin Panel -------------------------------------- #
s = new_slide("bg_admin.png", focus="left")
kicker_title(s, "Architecture · Component", "Filament Admin Panel", accent=GREEN)
txt(s, MX, 2.4, 7.4, 0.7,
    [R("The administration dashboard enables administrators to manage the "
       "entire platform, including:", 16, WHITE, FONT_TITLE, True)],
    line_spacing=1.1)
bullets(s, [
    "Products, categories, and brands",
    "Coupons and promotions",
    "Orders, payments, and delivery status",
    "Product reviews",
    "Group ride requests",
    "Other platform content and resources",
], MX, 3.25, 7.4, gap=0.1)
footer(s, 6)

# ---- Slide 7 : n8n Automation -------------------------------------------- #
s = new_slide("bg_automation.png", focus="left")
kicker_title(s, "Architecture · Component", "Automation Workflows (n8n)",
             accent=BLUE, title_size=36)
txt(s, MX, 2.45, 7.4, 0.4,
    [R("Automated workflows execute scheduled tasks before upcoming rides "
       "by:", 16, WHITE, FONT_TITLE, True)], line_spacing=1.1)
bullets(s, [
    "Retrieving ride participants",
    "Calling AI services",
    "Sending generated results to the backend for storage",
    "Triggering notifications to users",
], MX, 3.15, 7.4, gap=0.13)
footer(s, 7)

# ---- Slide 8 : AI Layer --------------------------------------------------- #
s = new_slide("bg_ai.png", focus="left")
kicker_title(s, "Architecture · Component",
             "AI Layer — Gemini / LLMs", accent=GREEN, title_size=36)
txt(s, MX, 2.45, 7.2, 0.4,
    [R("AI generates personalized Arabic recommendations before each ride, "
       "including:", 16, WHITE, FONT_TITLE, True)], line_spacing=1.1)
bullets(s, [
    "Health advice",
    "Weather-based clothing recommendations",
    "Safety guidance",
], MX, 3.2, 7.2, gap=0.14)
txt(s, MX, 4.5, 7.2, 0.8,
    [R("The generated recommendations are based on rider information, ride "
       "details, and environmental conditions.", 15, MUTED, FONT_LIGHT)],
    line_spacing=1.15)
footer(s, 8)

# ---- Slide 9 : Weather Service ------------------------------------------- #
s = new_slide("bg_weather.png", focus="left")
kicker_title(s, "Architecture · Component",
             "Weather Service — Open-Meteo", accent=BLUE, title_size=36)
card_panel(s, MX, 2.7, 7.2, 1.7, alpha=40, accent=BLUE)
txt(s, MX + 0.35, 2.95, 6.6, 1.3,
    [R("The weather service retrieves forecasts using the ride's starting "
       "coordinates and scheduled time, enabling personalized clothing and "
       "safety recommendations.", 18, WHITE, FONT_BODY)], line_spacing=1.2)
footer(s, 9)

# ---- Slide 10 : FCM ------------------------------------------------------- #
s = new_slide("bg_fcm.png", focus="left")
kicker_title(s, "Architecture · Component",
             "Firebase Cloud Messaging", accent=GREEN, title_size=36)
card_panel(s, MX, 2.7, 7.4, 1.9, alpha=40, accent=GREEN)
txt(s, MX + 0.35, 2.95, 6.8, 1.5,
    [R("FCM delivers push notifications to registered devices while keeping "
       "the complete notification history available inside the application "
       "(In-App Notifications).", 18, WHITE, FONT_BODY)], line_spacing=1.2)
footer(s, 10)

# ---- Slide 11 : Rider — Ride Management ---------------------------------- #
s = new_slide("bg_ridemgmt.png", focus="left")
kicker_title(s, "Section 2 · Rider Features", "Ride Management", accent=GREEN)
bullets(s, [
    "Browse available rides",
    "View ride details",
    "Join rides",
    "Cancel participation within the allowed timeframe",
    "View ride history and results",
    "Receive ride-related notifications",
], MX, 2.55, 7.4, gap=0.14)
footer(s, 11)

# ---- Slide 12 : Rider — Profile & Group Ride Requests -------------------- #
s = new_slide("bg_group.png", focus="cover")
kicker_title(s, "Section 2 · Rider Features",
             "Profile & Group Ride Requests", accent=BLUE, title_size=34)
card_panel(s, MX, 2.5, 5.5, 3.6, alpha=42, accent=BLUE)
bullets(s, [
    "View and update account information",
    "Manage health and fitness information (when applicable)",
], MX + 0.32, 2.8, 4.9, gap=0.14, title="USER PROFILE", title_color=BLUE)
card_panel(s, 6.9, 2.5, 5.5, 3.6, alpha=42, accent=GREEN)
bullets(s, [
    "Create private / group ride requests",
    "Track request status (Pending, Approved, Rejected)",
    "Edit requests while they remain pending",
], 7.22, 2.8, 4.9, gap=0.14,
    title="GROUP RIDE REQUESTS — USERS CAN:", title_color=GREEN)
footer(s, 12)

# ---- Slide 13 : Rider — Notifications ------------------------------------ #
s = new_slide("bg_fcm.png", focus="left")
kicker_title(s, "Section 2 · Rider Features", "Notifications", accent=GREEN)
bullets(s, [
    "Receive push notifications",
    "View notification list",
    "Read notification details inside the application",
], MX, 2.7, 7.2, gap=0.16, size=17)
card_panel(s, MX, 4.7, 7.2, 0.95, alpha=36, accent=BLUE)
txt(s, MX + 0.32, 4.9, 6.6, 0.6,
    [R("In-App Notifications keep the full history available even when push "
       "delivery is off.", 14, MUTED, FONT_LIGHT)], line_spacing=1.1)
footer(s, 13)

# ---- Slide 14 : Rider — E-Commerce Store (chip grid) --------------------- #
s = new_slide("bg_store.png", focus="cover")
kicker_title(s, "Section 2 · Rider Features",
             "E-Commerce Store", accent=BLUE)
txt(s, MX, 2.15, 9, 0.4, [R("The store includes:", 15, WHITE, FONT_TITLE, True)])
store_items = [
    "Product catalog browsing", "Categories and brands", "Product details",
    "Customer reviews", "Shopping cart management", "Quantity updates",
    "Stock validation", "Wishlist management",
    "Coupon application during checkout", "Order creation", "Order tracking",
    "Order cancellation (business rules)", "Product review submission",
]
cols = 3
cw, ch, gapx, gapy = 3.78, 0.62, 0.2, 0.16
x0, y0 = MX, 2.62
for i, it in enumerate(store_items):
    r, c = divmod(i, cols)
    x = x0 + c * (cw + gapx)
    y = y0 + r * (ch + gapy)
    card = rect(s, x, y, cw, ch, PANEL, alpha=52,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        card.adjustments[0] = 0.12
    except Exception:
        pass
    rect(s, x + 0.18, y + ch / 2 - 0.06, 0.12, 0.12,
         GREEN if i % 2 == 0 else BLUE, shape=MSO_SHAPE.OVAL)
    txt(s, x + 0.42, y, cw - 0.5, ch, [R(it, 12.5, WHITE, FONT_BODY)],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=0.98)
footer(s, 14)

# ---- Slide 15 : Coach Features ------------------------------------------- #
s = new_slide("bg_coach.png", focus="left")
kicker_title(s, "Section 3 · Coach Features",
             "Coach Features (If Enabled)", accent=GREEN, title_size=36)
txt(s, MX, 2.45, 7, 0.4, [R("Coaches can:", 16, WHITE, FONT_TITLE, True)])
bullets(s, [
    "Sign in securely",
    "View assigned rides",
    "Monitor rider GPS locations",
    "Track attendance",
    "Handle ride exceptions",
    "Receive ride notifications",
], MX, 2.95, 7.2, gap=0.12)
footer(s, 15)

# ---- Slide 16 : Admin — Store & Coupon Management ------------------------ #
s = new_slide("bg_admin.png", focus="cover")
kicker_title(s, "Section 4 · Administration (Filament)",
             "Store & Coupon Management", accent=BLUE, title_size=34)
card_panel(s, MX, 2.5, 5.5, 3.85, alpha=42, accent=BLUE)
bullets(s, [
    "Products", "Categories", "Brands", "Product activation / deactivation",
    "Product editing", "Product deletion",
], MX + 0.32, 2.8, 4.9, gap=0.075,
    title="STORE MANAGEMENT — MANAGE:", title_color=BLUE)
card_panel(s, 6.9, 2.5, 5.5, 3.85, alpha=42, accent=GREEN)
bullets(s, [
    "Percentage discounts", "Fixed amount discounts", "Validity periods",
    "Usage limits",
], 7.22, 2.8, 4.9, gap=0.12,
    title="COUPON MANAGEMENT — SUPPORT INCLUDES:", title_color=GREEN)
footer(s, 16)

# ---- Slide 17 : Admin — Order Management & Product Reviews --------------- #
s = new_slide("bg_orders.png", focus="cover")
kicker_title(s, "Section 4 · Administration (Filament)",
             "Order Management & Reviews", accent=GREEN, title_size=34)
card_panel(s, MX, 2.5, 5.7, 3.95, alpha=42, accent=BLUE)
ny = bullets(s, [
    "Order status", "Payment status", "Delivery status", "Delivery dates",
    "Internal administrative notes",
], MX + 0.32, 2.8, 5.1, gap=0.075,
    title="ORDER MANAGEMENT — UPDATE:", title_color=BLUE)
txt(s, MX + 0.32, ny + 0.05, 5.0, 0.5,
    [R("Order items and totals remain read-only.", 13, GREEN, FONT_TITLE,
       True)])
card_panel(s, 7.1, 2.5, 5.3, 3.95, alpha=42, accent=GREEN)
bullets(s, [
    "Approve reviews", "Hide reviews", "Delete reviews",
], 7.42, 2.8, 4.7, gap=0.14,
    title="PRODUCT REVIEWS — ADMINS CAN:", title_color=GREEN)
footer(s, 17)

# ---- Slide 18 : Admin — Group Requests & Platform Content --------------- #
s = new_slide("bg_admin.png", focus="cover")
kicker_title(s, "Section 4 · Administration (Filament)",
             "Group Requests & Platform Content", accent=BLUE, title_size=32)
card_panel(s, MX, 2.5, 5.7, 4.0, alpha=42, accent=GREEN)
bullets(s, [
    "View submitted requests", "Review request details",
    "Approve or reject requests", "Add administrative notes",
    "Prevent duplicate processing of completed requests",
], MX + 0.32, 2.8, 5.1, gap=0.09,
    title="GROUP RIDE REQUESTS — ADMINS CAN:", title_color=GREEN)
card_panel(s, 7.1, 2.5, 5.3, 4.0, alpha=42, accent=BLUE)
bullets(s, [
    "Rides", "Participants", "Events", "Coaches", "Memories",
    "Fitness records", "Other platform resources",
], 7.42, 2.8, 4.7, gap=0.058,
    title="PLATFORM CONTENT (VIA FILAMENT):", title_color=BLUE)
footer(s, 18)

# ---- Slide 19 : Automation & AI — Health Tip Workflow ------------------- #
s = new_slide("bg_health.png", focus="left")
kicker_title(s, "Section 5 · Automation & AI",
             "Health Tip Workflow", accent=GREEN, title_size=36)
txt(s, MX, 2.4, 8.6, 0.4,
    [R("Before each scheduled ride, n8n automatically executes predefined "
       "workflows. The workflow:", 14, MUTED, FONT_LIGHT)], line_spacing=1.1)
bullets(s, [
    "Retrieves participants of upcoming rides",
    "Reads ride information",
    "Retrieves rider fitness profiles (if available)",
    "Generates personalized health advice in Arabic using AI",
    "Sends the generated recommendation to the backend",
    "Stores it as a  pre_ride_health_tip  notification",
    "Sends push notifications through FCM (if enabled)",
    "Prevents duplicate notifications within a configured time window",
], MX, 3.0, 8.0, gap=0.045, size=14.5)
footer(s, 19)

# ---- Slide 20 : Automation & AI — Weather & Clothing Workflow ----------- #
s = new_slide("bg_weather.png", focus="left")
kicker_title(s, "Section 5 · Automation & AI",
             "Weather & Clothing Workflow", accent=BLUE, title_size=34)
ny = bullets(s, [
    "Retrieves ride information and participants",
    "Obtains ride coordinates and start time",
    "Requests weather forecasts",
    "Generates an AI summary (weather conditions, recommended clothing, "
    "safety precautions)",
    "Sends the generated advice to the backend",
    "Stores it as a  pre_ride_weather  notification",
    "Optionally sends a push notification through FCM",
], MX, 2.45, 8.0, gap=0.05, size=14.5)
card_panel(s, MX, ny + 0.08, 8.0, 0.78, alpha=36, accent=GREEN)
txt(s, MX + 0.3, ny + 0.22, 7.5, 0.5,
    [R("Even when push notifications are disabled, all generated "
       "notifications remain accessible inside the application.", 13, WHITE,
       FONT_BODY)], line_spacing=1.05)
footer(s, 20)

# ---- Slide 21 : Road Safety & Road Condition Analysis ------------------- #
s = new_slide("bg_roadsafety.png", focus="left")
kicker_title(s, "Section 6 · Road Safety",
             "Road Condition Analysis", accent=GREEN, title_size=36)
txt(s, MX, 2.4, 7.6, 0.7,
    [R("The platform supports intelligent road monitoring through smartphone "
       "sensors.", 16, MUTED, FONT_BODY)], line_spacing=1.1)
txt(s, MX, 3.15, 7.4, 0.4,
    [R("Road Tracking Mode — the mobile application collects:", 15, WHITE,
       FONT_TITLE, True)])
# sensor chips
sensors = [("GPS location", GREEN), ("Accelerometer data", BLUE),
           ("Gyroscope data", GREEN)]
cx = MX
for name, col in sensors:
    w = 0.5 + len(name) * 0.1
    card = rect(s, cx, 3.7, w, 0.62, PANEL, alpha=52,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        card.adjustments[0] = 0.2
    except Exception:
        pass
    rect(s, cx + 0.2, 3.94, 0.13, 0.13, col, shape=MSO_SHAPE.OVAL)
    txt(s, cx + 0.44, 3.7, w, 0.62, [R(name, 13.5, WHITE, FONT_BODY)],
        anchor=MSO_ANCHOR.MIDDLE)
    cx += w + 0.22
card_panel(s, MX, 4.7, 7.4, 0.85, alpha=36, accent=BLUE)
txt(s, MX + 0.3, 4.88, 6.9, 0.5,
    [R("The collected information is transmitted to the backend.", 15, WHITE,
       FONT_BODY)], anchor=MSO_ANCHOR.MIDDLE)
footer(s, 21)

# ---- Slide 22 : Deep Learning Road Classification ----------------------- #
s = new_slide("bg_deeplearning.png", focus="cover")
kicker_title(s, "Section 6 · Road Safety",
             "Deep Learning Road Classification", accent=BLUE, title_size=32)
txt(s, MX, 2.35, 11, 0.4,
    [R("An LSTM deep learning model classifies road conditions into "
       "categories such as:", 15, WHITE, FONT_TITLE, True)])
# category chips
cats = [("Normal road", GREEN), ("Pothole", BLUE), ("Speed bump", GREEN)]
cx = MX
for name, col in cats:
    w = 2.1
    card = rect(s, cx, 2.85, w, 0.7, PANEL, alpha=55,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        card.adjustments[0] = 0.18
    except Exception:
        pass
    grad_bar(s, cx, 2.85, w, 0.05, (col[0], col[1], col[2]),
             (INK[0], INK[1], INK[2]))
    txt(s, cx, 2.85, w, 0.7, [R(name, 15, WHITE, FONT_TITLE, True)],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    cx += w + 0.25
card_panel(s, MX, 3.95, 5.6, 2.3, alpha=42, accent=GREEN)
bullets(s, [
    "Its location is stored in the database.",
    "It may be displayed on the map.",
    "It can be used for future safety alerts.",
], MX + 0.32, 4.22, 4.9, gap=0.12,
    title="WHEN AN OBSTACLE IS DETECTED:", title_color=GREEN)
card_panel(s, 6.8, 3.95, 5.6, 2.3, alpha=42, accent=BLUE)
txt(s, 7.12, 4.22, 5.0, 0.4,
    [R("PROXIMITY WARNING", 15, BLUE, FONT_TITLE, True)])
txt(s, 7.12, 4.72, 5.0, 1.4,
    [R("If a rider approaches an obstacle within a configurable distance "
       "(e.g., 5 meters), the application can issue a warning notification.",
       15, MUTED, FONT_BODY)], line_spacing=1.15)
footer(s, 22)

# ---- Slide 23 : Expected Project Outcomes -------------------------------- #
s = new_slide("bg_outcomes.png", focus="left")
kicker_title(s, "Section 7 · Conclusion",
             "Expected Project Outcomes", accent=GREEN, title_size=36)
txt(s, MX, 2.35, 8, 0.4, [R("Ride-ON-X delivers:", 15, WHITE, FONT_TITLE, True)])
outcomes = [
    "A fully organized cycling experience with rides, events, groups, and "
    "performance tracking.",
    "A complete e-commerce experience from browsing products to placing "
    "orders and submitting reviews.",
    "Intelligent pre-ride communication powered by AI, including health, "
    "weather, clothing, and safety recommendations.",
    "Reliable notifications through both in-app storage and Firebase Cloud "
    "Messaging.",
    "Efficient platform management through the Filament Admin Panel, "
    "including products, orders, reviews, coupons, group ride requests, and "
    "platform content management.",
]
cy = 2.82
for i, it in enumerate(outcomes):
    card = rect(s, MX, cy, 8.4, 0.72, PANEL, alpha=44,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        card.adjustments[0] = 0.09
    except Exception:
        pass
    grad_bar(s, MX, cy, 0.09, 0.72, (BLUE[0], BLUE[1], BLUE[2]),
             (GREEN[0], GREEN[1], GREEN[2]))
    txt(s, MX + 0.32, cy, 7.9, 0.72, [R(it, 12.5, WHITE, FONT_BODY)],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.0)
    cy += 0.82
footer(s, 23)

# ---- Slide 24 : Thank You ------------------------------------------------ #
s = new_slide("bg_hero.png", focus="cover")
grad_bar(s, 0, 3.0, 0.0, 0.0, (0, 0, 0), (0, 0, 0))  # no-op safety
txt(s, 0, 2.55, SW, 1.4, [R("Thank You", 66, WHITE, FONT_BLACK, True)],
    align=PP_ALIGN.CENTER)
line = grad_bar(s, SW / 2 - 1.4, 3.95, 2.8, 0.05,
                (BLUE[0], BLUE[1], BLUE[2]), (GREEN[0], GREEN[1], GREEN[2]))
txt(s, 0, 4.15, SW, 0.6,
    [R("Ride-ON-X  —  Ride Smarter. Ride Safer.", 22, MUTED, FONT_LIGHT)],
    align=PP_ALIGN.CENTER)
txt(s, 0, 4.95, SW, 0.5,
    [R("Mobile App  ·  Laravel  ·  Filament  ·  n8n  ·  AI  ·  FCM", 13,
       BLUE, FONT_TITLE, True)], align=PP_ALIGN.CENTER)
footer(s, 24)

prs.save(OUT)
print("Saved:", OUT)
print("Slides:", len(prs.slides._sldIdLst))

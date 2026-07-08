"""Builds the Ride-ON-X PowerPoint presentation.

Modern dark theme blending technology + cycling. Full-bleed AI-generated
background images with baked-in dark overlays, translucent glass panels,
custom line icons, and hand-built diagrams. All textual content is taken
verbatim from the project description (nothing changed or omitted)."""
import os
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_AUTO_SIZE
from pptx.oxml.ns import qn

import icons as icons_mod

HERE = os.path.dirname(os.path.abspath(__file__))
BG_SRC = os.path.join(HERE, "backgrounds")
BG_OUT = os.path.join(HERE, "_processed")
ICON_DIR = os.path.join(HERE, "icons")
OUT_PPTX = os.path.join(HERE, "Ride-ON-X.pptx")

# ----------------------------------------------------------------------------
# Palette
INK = RGBColor(0x0A, 0x0E, 0x14)
PANEL = RGBColor(0x10, 0x18, 0x22)
PANEL_HI = RGBColor(0x16, 0x20, 0x2C)
TEXT = RGBColor(0xF2, 0xF6, 0xFA)
MUTED = RGBColor(0xAE, 0xBB, 0xC7)
FAINT = RGBColor(0x8A, 0x99, 0xA6)
BLUE = RGBColor(0x36, 0xA6, 0xFF)
BLUE_D = RGBColor(0x1E, 0x6F, 0xE0)
GREEN = RGBColor(0x2A, 0xD6, 0x9C)
GREEN_D = RGBColor(0x18, 0xA6, 0x78)
STROKE = RGBColor(0x2C, 0x3A, 0x49)

HEAD_FONT = "Segoe UI Semibold"
BODY_FONT = "Segoe UI"

EMU_IN = 914400
SW = 13.333
SH = 7.5

# ----------------------------------------------------------------------------
# Background processing: cover-crop to 16:9 + dark overlay gradients

def process_backgrounds():
    os.makedirs(BG_OUT, exist_ok=True)
    tw, th = 1920, 1080
    for fn in os.listdir(BG_SRC):
        if not fn.endswith(".png"):
            continue
        img = Image.open(os.path.join(BG_SRC, fn)).convert("RGB")
        w, h = img.size
        scale = max(tw / w, th / h)
        img = img.resize((int(w * scale) + 1, int(h * scale) + 1))
        w, h = img.size
        left = (w - tw) // 2
        top = (h - th) // 2
        img = img.crop((left, top, left + tw, top + th))

        # uniform darken
        ov = Image.new("RGB", (tw, th), (5, 8, 12))
        img = Image.blend(img, ov, 0.52)

        # gradient overlays for text zones (left panel + bottom + top)
        grad = Image.new("L", (tw, th), 0)
        gd = ImageDraw.Draw(grad)
        for x in range(tw):
            a = max(0, int(150 * (1 - x / (tw * 0.62))))
            gd.line([(x, 0), (x, th)], fill=a)
        black = Image.new("RGB", (tw, th), (4, 7, 11))
        img = Image.composite(black, img, grad)

        # bottom vignette
        vg = Image.new("L", (tw, th), 0)
        vd = ImageDraw.Draw(vg)
        for y in range(th):
            a = max(0, int(150 * ((y - th * 0.68) / (th * 0.32)))) if y > th * 0.68 else 0
            vd.line([(0, y), (tw, y)], fill=min(a, 150))
        img = Image.composite(black, img, vg)
        # top slight
        tg = Image.new("L", (tw, th), 0)
        td = ImageDraw.Draw(tg)
        for y in range(int(th * 0.22)):
            a = int(120 * (1 - y / (th * 0.22)))
            td.line([(0, y), (tw, y)], fill=a)
        img = Image.composite(black, img, tg)

        img.save(os.path.join(BG_OUT, fn), quality=90)


# ----------------------------------------------------------------------------
# Low-level helpers

def _apply_alpha(srgb, alpha):
    for a in srgb.findall(qn("a:alpha")):
        srgb.remove(a)
    el = srgb.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))})
    srgb.append(el)


def _solid(shape, color, alpha=None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if alpha is not None:
        spPr = shape._element.spPr
        srgb = spPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        _apply_alpha(srgb, alpha)


def _no_line(shape):
    shape.line.fill.background()


def _line(shape, color, width=1.0, alpha=None):
    shape.line.color.rgb = color
    shape.line.width = Pt(width)
    if alpha is not None:
        ln = shape.line._get_or_add_ln()
        sf = ln.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        for a in sf.findall(qn("a:alpha")):
            sf.remove(a)
        el = sf.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))})
        sf.append(el)


def _shadow_off(shape):
    try:
        shape.shadow.inherit = False
    except Exception:
        pass
    try:
        spPr = shape._element.spPr
        for e in spPr.findall(qn("a:effectLst")):
            spPr.remove(e)
        spPr.append(spPr.makeelement(qn("a:effectLst"), {}))
    except Exception:
        pass


def rect(slide, x, y, w, h, fill=None, alpha=None, line=None, lw=1.0,
         lalpha=None, radius=True, shape=None):
    st = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    sp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    _shadow_off(sp)
    if fill is None:
        sp.fill.background()
    else:
        _solid(sp, fill, alpha)
    if line is None:
        _no_line(sp)
    else:
        _line(sp, line, lw, lalpha)
    if radius and st == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = 0.06
        except Exception:
            pass
    return sp


def oval(slide, x, y, w, h, fill=None, alpha=None, line=None, lw=1.0, lalpha=None):
    sp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    _shadow_off(sp)
    if fill is None:
        sp.fill.background()
    else:
        _solid(sp, fill, alpha)
    if line is None:
        _no_line(sp)
    else:
        _line(sp, line, lw, lalpha)
    return sp


def connector(slide, x1, y1, x2, y2, color, width=1.5, dash=None, alpha=None):
    cn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                    Inches(x2), Inches(y2))
    cn.line.color.rgb = color
    cn.line.width = Pt(width)
    if alpha is not None:
        ln = cn.line._get_or_add_ln()
        sf = ln.find(qn("a:solidFill")).find(qn("a:srgbClr"))
        el = sf.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))})
        sf.append(el)
    if dash:
        ln = cn.line._get_or_add_ln()
        d = ln.makeelement(qn("a:prstDash"), {"val": dash})
        ln.append(d)
    _shadow_off(cn)
    return cn


def icon(slide, name, x, y, size):
    p = os.path.join(ICON_DIR, f"{name}.png")
    return slide.shapes.add_picture(p, Inches(x), Inches(y), Inches(size), Inches(size))


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space=1.0, wrap=True):
    """runs: list of paragraphs; each paragraph is list of (txt, size, color, bold,
    font, italic) tuples OR a dict with para-level opts."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        opts = {}
        if isinstance(para, tuple) and isinstance(para[0], list):
            para, opts = para[0], para[1]
        p.line_spacing = opts.get("ls", space)
        if "before" in opts:
            p.space_before = Pt(opts["before"])
        if "after" in opts:
            p.space_after = Pt(opts["after"])
        for run in para:
            txt, size, color = run[0], run[1], run[2]
            bold = run[3] if len(run) > 3 else False
            font = run[4] if len(run) > 4 else BODY_FONT
            italic = run[5] if len(run) > 5 else False
            r = p.add_run()
            r.text = txt
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.bold = bold
            r.font.name = font
            r.font.italic = italic
    return tb


# ----------------------------------------------------------------------------
# Composite helpers

def new_slide(prs, bg):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(os.path.join(BG_OUT, bg), 0, 0,
                             Inches(SW), Inches(SH))
    return slide


def brand_bar(slide):
    rect(slide, 0, 0, SW, 0.09, fill=BLUE, radius=False)
    rect(slide, 0, 0, SW * 0.5, 0.09, fill=GREEN, radius=False)


def kicker(slide, txt, x=0.9, y=0.62, accent=GREEN):
    rect(slide, x, y + 0.06, 0.36, 0.055, fill=accent, radius=False)
    text(slide, x + 0.46, y - 0.09, 6.5, 0.4,
         [[(txt.upper(), 13, accent, True, HEAD_FONT)]])


def heading(slide, txt, x=0.9, y=0.95, w=11.5, size=33):
    text(slide, x, y, w, 1.0, [[(txt, size, TEXT, True, HEAD_FONT)]])


def footer(slide, idx, total=16):
    rect(slide, 0, SH - 0.045, SW, 0.045, fill=BLUE, radius=False)
    text(slide, 0.9, SH - 0.52, 6.0, 0.3,
         [[("RIDE-ON-X", 9.5, FAINT, True, HEAD_FONT),
           ("   |   AI-Powered Cycling Platform", 9.5, FAINT, False)]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(slide, SW - 2.4, SH - 0.52, 1.5, 0.3,
         [[(f"{idx:02d}", 11, GREEN, True, HEAD_FONT),
           (f" / {total:02d}", 10, FAINT, False)]],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def icon_badge(slide, name, x, y, d=0.62, accent=BLUE):
    oval(slide, x, y, d, d, fill=accent, alpha=90)
    pad = d * 0.22
    icon(slide, name, x + pad, y + pad, d - 2 * pad)


def bullets(slide, x, y, w, h, items, size=12.5, accent=GREEN, ls=1.12,
            gap=5, anchor=MSO_ANCHOR.TOP):
    paras = []
    for it in items:
        paras.append(([("•  ", size, accent, True), (it, size, MUTED, False)],
                      {"ls": ls, "after": gap}))
    text(slide, x, y, w, h, paras, anchor=anchor)


def panel(slide, x, y, w, h, alpha=42, accent=None):
    # boost for text readability while keeping a translucent glass feel
    alpha = min(alpha + 26, 86)
    p = rect(slide, x, y, w, h, fill=PANEL, alpha=alpha, line=STROKE, lw=1.0, lalpha=60)
    if accent:
        rect(slide, x, y + 0.12, 0.06, h - 0.24, fill=accent, radius=False)
    return p


def card(slide, x, y, w, h, icon_name, title, items, accent=BLUE, tsize=15,
         bsize=11.5):
    panel(slide, x, y, w, h, alpha=46)
    icon_badge(slide, icon_name, x + 0.28, y + 0.28, 0.66, accent)
    text(slide, x + 1.06, y + 0.30, w - 1.25, 0.7,
         [[(title, tsize, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    rect(slide, x + 0.3, y + 1.06, w - 0.6, 0.014, fill=STROKE, radius=False)
    bullets(slide, x + 0.32, y + 1.2, w - 0.6, h - 1.35, items, size=bsize,
            accent=accent, gap=4)


# ============================================================================
# SLIDES

def slide_title(prs):
    s = new_slide(prs, "bg_title.png")
    brand_bar(s)
    icon_badge(s, "bike", 0.9, 1.55, 0.9, GREEN)
    text(s, 1.95, 1.62, 6, 0.7,
         [[("RIDE", 15, MUTED, True, HEAD_FONT), ("-ON-", 15, GREEN, True, HEAD_FONT),
           ("X", 15, MUTED, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.88, 2.72, 11.0, 2.0,
         [[("Ride-ON-X", 66, TEXT, True, HEAD_FONT)],
          ([("A Comprehensive AI-Powered Cycling Platform", 26, BLUE, True, HEAD_FONT)],
           {"before": 6})])
    text(s, 0.9, 4.55, 8.6, 1.0,
         [[("Mobile app, Laravel backend, Filament admin, n8n automation, and "
            "AI-powered services \u2014 built to elevate the cycling experience.",
            15, MUTED, False)]], space=1.2)
    # tag chips
    chips = ["Mobile App", "Laravel Backend", "Filament Admin", "n8n Automation",
             "AI / LLMs", "FCM"]
    cx = 0.9
    for i, c in enumerate(chips):
        cw = 0.34 + len(c) * 0.093
        acc = GREEN if i % 2 else BLUE
        rect(s, cx, 5.55, cw, 0.42, fill=acc, alpha=22, line=acc, lw=1.1, lalpha=75)
        text(s, cx, 5.55, cw, 0.42, [[(c, 11, TEXT, True, HEAD_FONT)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        cx += cw + 0.18
    text(s, 0.9, SH - 0.62, 11, 0.3,
         [[("Project Defense  \u00b7  System Overview & Design", 12, FAINT, True, HEAD_FONT)]])


def slide_overview(prs):
    s = new_slide(prs, "bg_overview.png")
    brand_bar(s)
    kicker(s, "Overview")
    heading(s, "One Platform for the Complete Cycling Experience")
    panel(s, 0.9, 1.95, 5.15, 4.7, alpha=52, accent=GREEN)
    text(s, 1.2, 2.25, 4.6, 4.2,
         [([("Ride-ON-X", 14, GREEN, True, HEAD_FONT),
            (" is a comprehensive cycling platform consisting of a ", 13.5, MUTED, False),
            ("mobile application, Laravel backend, Filament admin panel, n8n "
             "automation workflows, and AI-powered services.", 13.5, TEXT, True)],
           {"ls": 1.22, "after": 10}),
          ([("The platform is designed to enhance the cycling experience by:",
             13.5, MUTED, False)], {"after": 8})],
         )
    bullets(s, 1.2, 4.55, 4.6, 2.0, [
        "Managing rides and events",
        "Tracking rider performance",
        "Improving safety",
        "Providing an integrated e-commerce store",
        "Delivering intelligent pre-ride notifications",
    ], size=12.5, accent=BLUE, gap=6)

    # Right: five building blocks
    blocks = [("phone", "Mobile Application", "Rider & Coach experience", BLUE),
              ("server", "Laravel Backend", "API & business logic", GREEN),
              ("sliders", "Filament Admin Panel", "Full platform management", BLUE),
              ("workflow", "n8n Automation", "Scheduled pre-ride workflows", GREEN),
              ("chip", "AI-Powered Services", "Personalized recommendations", BLUE)]
    bx, by, bw, bh = 6.35, 1.95, 6.05, 0.86
    for i, (ic, t, sub, acc) in enumerate(blocks):
        yy = by + i * (bh + 0.08)
        panel(s, bx, yy, bw, bh, alpha=48)
        icon_badge(s, ic, bx + 0.22, yy + 0.12, 0.6, acc)
        text(s, bx + 1.0, yy + 0.13, bw - 1.2, bh - 0.2,
             [[(t, 14.5, TEXT, True, HEAD_FONT)],
              ([(sub, 11.5, MUTED, False)], {"before": 1})],
             anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 2)


def _arch_node(slide, x, y, w, h, ic, title, sub, acc):
    panel(slide, x, y, w, h, alpha=62)
    rect(slide, x, y, w, 0.06, fill=acc, radius=False)
    icon_badge(slide, ic, x + 0.18, y + 0.18, 0.56, acc)
    text(slide, x + 0.86, y + 0.16, w - 1.0, 0.6,
         [[(title, 12.5, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.2, y + 0.82, w - 0.4, 0.5,
         [[(sub, 9.8, MUTED, False)]], space=1.05)


def slide_architecture(prs):
    s = new_slide(prs, "bg_architecture.png")
    brand_bar(s)
    kicker(s, "1. System Architecture", accent=BLUE)
    heading(s, "How the Components Connect")

    cw, ch = 3.1, 1.15
    cx = SW / 2 - cw / 2
    cy = 3.5
    bcx, bcy = cx + cw / 2, cy + ch / 2

    nodes = [
        (1.0, 2.05, "phone", "Mobile Application", "Rider & Coach app", GREEN),
        (5.12, 2.05, "sliders", "Filament Admin Panel", "Platform management", BLUE),
        (9.23, 2.05, "workflow", "n8n Automation", "Scheduled workflows", GREEN),
        (1.0, 4.9, "chip", "AI Layer (Gemini / LLMs)", "Arabic recommendations", BLUE),
        (5.12, 5.25, "weather", "Weather Service", "e.g., Open-Meteo forecasts", GREEN),
        (9.23, 4.9, "bell", "Firebase Cloud Messaging", "Push + in-app history", BLUE),
    ]
    nw, nh = 3.1, 1.28
    centers = [(x + nw / 2, y + nh / 2) for (x, y, *_ ) in nodes]

    # 1) connectors first (drawn behind the boxes for a clean look)
    for (px, py) in centers:
        connector(s, px, py, bcx, bcy, STROKE, 1.5, alpha=80)
    # dashed data-flow accents: n8n -> AI, AI -> Weather (behind boxes)
    connector(s, centers[2][0], centers[2][1], centers[3][0], centers[3][1], GREEN, 1.3, "sysDash", 45)
    connector(s, centers[3][0], centers[3][1], centers[4][0], centers[4][1], GREEN, 1.3, "sysDash", 45)

    # 2) central backend hub
    rect(s, cx, cy, cw, ch, fill=BLUE, alpha=20, line=BLUE, lw=2.0, lalpha=95)
    icon_badge(s, "server", cx + 0.26, cy + 0.28, 0.6, BLUE)
    text(s, cx + 0.98, cy + 0.18, cw - 1.1, ch - 0.34,
         [[("Laravel Backend", 15.5, TEXT, True, HEAD_FONT)],
          ([("API & Business Logic", 10.5, BLUE, True)], {"before": 1})],
         anchor=MSO_ANCHOR.MIDDLE)

    # 3) outer nodes on top
    for (x, y, ic, t, sub, acc) in nodes:
        _arch_node(s, x, y, nw, nh, ic, t, sub, acc)
    footer(s, 3)


def slide_arch_mobile_backend(prs):
    s = new_slide(prs, "bg_mobile_backend.png")
    brand_bar(s)
    kicker(s, "1. System Architecture", accent=GREEN)
    heading(s, "Mobile Application & Laravel Backend")
    # Mobile card
    x, y, w, h = 0.9, 1.95, 5.55, 4.7
    panel(s, x, y, w, h, alpha=50)
    icon_badge(s, "phone", x + 0.32, y + 0.32, 0.72, GREEN)
    text(s, x + 1.2, y + 0.34, w - 1.4, 0.75,
         [[("Mobile Application", 18, TEXT, True, HEAD_FONT)],
          ([("Rider & Coach", 12, GREEN, True)], {"before": 1})],
         anchor=MSO_ANCHOR.MIDDLE)
    rect(s, x + 0.34, y + 1.2, w - 0.68, 0.014, fill=STROKE, radius=False)
    text(s, x + 0.36, y + 1.36, w - 0.7, 1.1,
         [[("The mobile application allows users to:", 12.5, MUTED, False)]])
    bullets(s, x + 0.36, y + 1.85, w - 0.72, 2.6, [
        "Browse and join rides",
        "Manage ride requests",
        "Receive notifications",
        "Monitor performance",
        "Access the integrated online store",
    ], size=13, accent=GREEN, gap=7)
    # Backend card
    x2 = 6.88
    panel(s, x2, y, w, h, alpha=50)
    icon_badge(s, "server", x2 + 0.32, y + 0.32, 0.72, BLUE)
    text(s, x2 + 1.2, y + 0.34, w - 1.4, 0.75,
         [[("Laravel Backend", 18, TEXT, True, HEAD_FONT)],
          ([("API & Business Logic", 12, BLUE, True)], {"before": 1})],
         anchor=MSO_ANCHOR.MIDDLE)
    rect(s, x2 + 0.34, y + 1.2, w - 0.68, 0.014, fill=STROKE, radius=False)
    text(s, x2 + 0.36, y + 1.36, w - 0.7, 0.5,
         [[("The backend is responsible for:", 12.5, MUTED, False)]])
    bullets(s, x2 + 0.36, y + 1.82, w - 0.72, 2.7, [
        "User authentication and authorization",
        "Ride and user management",
        "Join/cancel ride business rules",
        "Shopping cart, wishlist, and order management",
        "Notification storage",
        "Sending push notifications through Firebase Cloud Messaging (FCM)",
    ], size=12, accent=BLUE, gap=5)
    footer(s, 4)


def slide_arch_admin_n8n(prs):
    s = new_slide(prs, "bg_admin_n8n.png")
    brand_bar(s)
    kicker(s, "1. System Architecture", accent=BLUE)
    heading(s, "Filament Admin Panel & n8n Automation")
    x, y, w, h = 0.9, 1.95, 5.55, 4.7
    panel(s, x, y, w, h, alpha=50)
    icon_badge(s, "sliders", x + 0.32, y + 0.32, 0.72, BLUE)
    text(s, x + 1.2, y + 0.34, w - 1.4, 0.75,
         [[("Filament Admin Panel", 18, TEXT, True, HEAD_FONT)],
          ([("Administration dashboard", 12, BLUE, True)], {"before": 1})],
         anchor=MSO_ANCHOR.MIDDLE)
    rect(s, x + 0.34, y + 1.2, w - 0.68, 0.014, fill=STROKE, radius=False)
    text(s, x + 0.36, y + 1.36, w - 0.7, 0.5,
         [[("Enables administrators to manage the entire platform, including:",
            12, MUTED, False)]], space=1.12)
    bullets(s, x + 0.36, y + 2.05, w - 0.72, 2.5, [
        "Products, categories, and brands",
        "Coupons and promotions",
        "Orders, payments, and delivery status",
        "Product reviews",
        "Group ride requests",
        "Other platform content and resources",
    ], size=12, accent=BLUE, gap=4)
    x2 = 6.88
    panel(s, x2, y, w, h, alpha=50)
    icon_badge(s, "workflow", x2 + 0.32, y + 0.32, 0.72, GREEN)
    text(s, x2 + 1.2, y + 0.34, w - 1.4, 0.75,
         [[("Automation Workflows (n8n)", 18, TEXT, True, HEAD_FONT)],
          ([("Scheduled pre-ride tasks", 12, GREEN, True)], {"before": 1})],
         anchor=MSO_ANCHOR.MIDDLE)
    rect(s, x2 + 0.34, y + 1.2, w - 0.68, 0.014, fill=STROKE, radius=False)
    text(s, x2 + 0.36, y + 1.36, w - 0.7, 0.5,
         [[("Automated workflows execute scheduled tasks before upcoming rides by:",
            12, MUTED, False)]], space=1.12)
    bullets(s, x2 + 0.36, y + 2.15, w - 0.72, 2.4, [
        "Retrieving ride participants",
        "Calling AI services",
        "Sending generated results to the backend for storage",
        "Triggering notifications to users",
    ], size=12.5, accent=GREEN, gap=8)
    footer(s, 5)


def slide_arch_ai_weather_fcm(prs):
    s = new_slide(prs, "bg_ai_weather.png")
    brand_bar(s)
    kicker(s, "1. System Architecture", accent=GREEN)
    heading(s, "AI Layer, Weather Service & Notifications")
    y = 1.95
    # AI (wide top)
    x, w, h = 0.9, 11.52, 2.0
    panel(s, x, y, w, h, alpha=50, accent=BLUE)
    icon_badge(s, "chip", x + 0.32, y + 0.34, 0.72, BLUE)
    text(s, x + 1.2, y + 0.32, 6.0, 0.75,
         [[("AI Layer  (Gemini / Large Language Models)", 17, TEXT, True, HEAD_FONT)],
          ([("Personalized Arabic recommendations before each ride", 12, BLUE, True)],
           {"before": 1})], anchor=MSO_ANCHOR.MIDDLE)
    # three pills
    pills = [("heart", "Health advice", BLUE), ("cloud", "Weather-based clothing recommendations", GREEN),
             ("shield", "Safety guidance", BLUE)]
    pw = 3.5
    px = x + 0.36
    for ic, t, acc in pills:
        rect(s, px, y + 1.2, pw, 0.62, fill=PANEL_HI, alpha=60, line=acc, lw=1.0, lalpha=55)
        icon(s, ic, px + 0.16, y + 1.32, 0.38)
        text(s, px + 0.66, y + 1.2, pw - 0.75, 0.62,
             [[(t, 11, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
        px += pw + 0.22
    text(s, x + 0.36, y + h - 0.02, w - 0.7, 0.4,
         [[("Recommendations are based on rider information, ride details, and "
            "environmental conditions.", 10.5, MUTED, False, BODY_FONT, True)]])

    # bottom two cards
    y2 = 4.55
    bw, bh = 5.66, 1.98
    panel(s, 0.9, y2, bw, bh, alpha=50)
    icon_badge(s, "weather", 0.9 + 0.28, y2 + 0.28, 0.66, GREEN)
    text(s, 0.9 + 1.06, y2 + 0.28, bw - 1.2, 0.66,
         [[("Weather Service", 15.5, TEXT, True, HEAD_FONT)],
          ([("e.g., Open-Meteo", 11, GREEN, True)], {"before": 1})], anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.9 + 0.32, y2 + 1.08, bw - 0.6, 0.85,
         [[("Retrieves forecasts using the ride\u2019s starting coordinates and "
            "scheduled time, enabling personalized clothing and safety "
            "recommendations.", 11.5, MUTED, False)]], space=1.14)
    x3 = 6.76
    panel(s, x3, y2, bw, bh, alpha=50)
    icon_badge(s, "bell", x3 + 0.28, y2 + 0.28, 0.66, BLUE)
    text(s, x3 + 1.06, y2 + 0.28, bw - 1.2, 0.66,
         [[("Firebase Cloud Messaging (FCM)", 15.5, TEXT, True, HEAD_FONT)],
          ([("Push + In-App Notifications", 11, BLUE, True)], {"before": 1})], anchor=MSO_ANCHOR.MIDDLE)
    text(s, x3 + 0.32, y2 + 1.08, bw - 0.6, 0.85,
         [[("Delivers push notifications to registered devices while keeping the "
            "complete notification history available inside the application "
            "(In-App Notifications).", 11.5, MUTED, False)]], space=1.14)
    footer(s, 6)


def slide_rider_features(prs):
    s = new_slide(prs, "bg_rider.png")
    brand_bar(s)
    kicker(s, "2. Rider Features", accent=GREEN)
    heading(s, "Everything a Rider Needs, in One App")
    y = 1.95
    cw, ch = 2.87, 4.7
    gap = 0.14
    x0 = 0.9
    card(s, x0, y, cw, ch, "route", "Ride Management", [
        "Browse available rides", "View ride details", "Join rides",
        "Cancel participation within the allowed timeframe",
        "View ride history and results", "Receive ride-related notifications",
    ], accent=GREEN, tsize=13.5, bsize=10.8)
    card(s, x0 + (cw + gap), y, cw, ch, "user", "User Profile", [
        "View and update account information",
        "Manage health and fitness information (when applicable)",
    ], accent=BLUE, tsize=13.5, bsize=11.5)
    card(s, x0 + 2 * (cw + gap), y, cw, ch, "users", "Group Ride Requests", [
        "Create private/group ride requests",
        "Track request status (Pending, Approved, Rejected)",
        "Edit requests while they remain pending",
    ], accent=GREEN, tsize=13.5, bsize=11.5)
    card(s, x0 + 3 * (cw + gap), y, cw, ch, "bell", "Notifications", [
        "Receive push notifications",
        "View notification list",
        "Read notification details inside the application",
    ], accent=BLUE, tsize=13.5, bsize=11.5)
    footer(s, 7)


def slide_store(prs):
    s = new_slide(prs, "bg_store.png")
    brand_bar(s)
    kicker(s, "2. Rider Features", accent=BLUE)
    heading(s, "Integrated E-Commerce Store")
    text(s, 0.9, 1.72, 11, 0.4,
         [[("The store includes a full shopping journey \u2014 from browsing to "
            "orders and reviews:", 13, MUTED, False)]])
    items = ["Product catalog browsing", "Categories and brands", "Product details",
             "Customer reviews", "Shopping cart management", "Quantity updates",
             "Stock validation", "Wishlist management",
             "Coupon application during checkout", "Order creation", "Order tracking",
             "Order cancellation (according to business rules)",
             "Product review submission"]
    ic_map = ["box", "layers", "receipt", "star", "cart", "sliders", "check",
              "heart", "tag", "receipt", "route", "alert", "star"]
    # 4-column grid of small chips
    cols = 4
    cw, ch = 2.87, 0.94
    gx, gy = 0.14, 0.16
    x0, y0 = 0.9, 2.35
    for i, (it, ic) in enumerate(zip(items, ic_map)):
        r, c = divmod(i, cols)
        x = x0 + c * (cw + gx)
        y = y0 + r * (ch + gy)
        acc = GREEN if (i % 2 == 0) else BLUE
        panel(s, x, y, cw, ch, alpha=48)
        icon_badge(s, ic, x + 0.16, y + 0.16, 0.6, acc)
        text(s, x + 0.86, y + 0.1, cw - 0.98, ch - 0.16,
             [[(it, 11, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 8)


def slide_coach(prs):
    s = new_slide(prs, "bg_coach.png")
    brand_bar(s)
    kicker(s, "3. Coach Features", accent=GREEN)
    heading(s, "Coach Features  (If Enabled)")
    panel(s, 0.9, 1.95, 4.5, 4.7, alpha=52, accent=GREEN)
    icon_badge(s, "user", 1.25, 2.35, 0.9, GREEN)
    text(s, 1.25, 3.45, 3.9, 2.6,
         [[("Coaches gain a dedicated toolset to lead rides, oversee riders, and "
            "respond to on-road situations in real time.", 13.5, MUTED, False)]],
         space=1.25)
    caps = [("key", "Sign in securely", BLUE),
            ("route", "View assigned rides", GREEN),
            ("gps", "Monitor rider GPS locations", BLUE),
            ("check", "Track attendance", GREEN),
            ("alert", "Handle ride exceptions", BLUE),
            ("bell", "Receive ride notifications", GREEN)]
    x0, y0 = 5.75, 1.95
    cw, ch = 3.28, 1.44
    gx, gy = 0.16, 0.18
    for i, (ic, t, acc) in enumerate(caps):
        r, c = divmod(i, 2)
        x = x0 + c * (cw + gx)
        y = y0 + r * (ch + gy)
        panel(s, x, y, cw, ch, alpha=48)
        rect(s, x, y, cw, 0.06, fill=acc, radius=False)
        icon_badge(s, ic, x + 0.24, y + 0.26, 0.66, acc)
        text(s, x + 0.26, y + 0.98, cw - 0.5, 0.4,
             [[(t, 12.5, TEXT, True, HEAD_FONT)]])
    footer(s, 9)


def slide_admin1(prs):
    s = new_slide(prs, "bg_admin.png")
    brand_bar(s)
    kicker(s, "4. Administration Features (Filament)", accent=BLUE)
    heading(s, "Store, Coupons & Orders")
    y = 1.95
    cw, ch = 3.82, 4.7
    gap = 0.13
    x0 = 0.9
    card(s, x0, y, cw, ch, "box", "Store Management", [
        "Products", "Categories", "Brands", "Product activation/deactivation",
        "Product editing", "Product deletion",
    ], accent=BLUE, tsize=14.5, bsize=12)
    card(s, x0 + (cw + gap), y, cw, ch, "tag", "Coupon Management", [
        "Percentage discounts", "Fixed amount discounts", "Validity periods",
        "Usage limits",
    ], accent=GREEN, tsize=14.5, bsize=12)
    x3 = x0 + 2 * (cw + gap)
    panel(s, x3, y, cw, ch, alpha=46)
    icon_badge(s, "receipt", x3 + 0.28, y + 0.28, 0.66, BLUE)
    text(s, x3 + 1.06, y + 0.30, cw - 1.25, 0.7,
         [[("Order Management", 14.5, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    rect(s, x3 + 0.3, y + 1.06, cw - 0.6, 0.014, fill=STROKE, radius=False)
    text(s, x3 + 0.32, y + 1.18, cw - 0.6, 0.4,
         [[("Administrators can update:", 11.5, MUTED, False)]])
    bullets(s, x3 + 0.32, y + 1.62, cw - 0.6, 2.2, [
        "Order status", "Payment status", "Delivery status", "Delivery dates",
        "Internal administrative notes",
    ], size=12, accent=BLUE, gap=4)
    rect(s, x3 + 0.32, y + ch - 0.72, cw - 0.64, 0.5, fill=GREEN, alpha=14,
         line=GREEN, lw=1.0, lalpha=55)
    text(s, x3 + 0.32, y + ch - 0.72, cw - 0.64, 0.5,
         [[("Order items and totals remain read-only.", 10.8, GREEN, True, HEAD_FONT)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 10)


def slide_admin2(prs):
    s = new_slide(prs, "bg_admin2.png")
    brand_bar(s)
    kicker(s, "4. Administration Features (Filament)", accent=GREEN)
    heading(s, "Reviews, Requests & Content")
    y = 1.95
    cw, ch = 3.82, 4.7
    gap = 0.13
    x0 = 0.9
    card(s, x0, y, cw, ch, "star", "Product Reviews", [
        "Approve reviews", "Hide reviews", "Delete reviews",
    ], accent=BLUE, tsize=14.5, bsize=12.5)
    card(s, x0 + (cw + gap), y, cw, ch, "users", "Group Ride Requests", [
        "View submitted requests", "Review request details",
        "Approve or reject requests", "Add administrative notes",
        "Prevent duplicate processing of completed requests",
    ], accent=GREEN, tsize=14.5, bsize=11.8)
    card(s, x0 + 2 * (cw + gap), y, cw, ch, "layers", "Platform Content Management", [
        "Rides", "Participants", "Events", "Coaches", "Memories",
        "Fitness records", "Other platform resources",
    ], accent=BLUE, tsize=14, bsize=11.8)
    footer(s, 11)


def flow_steps(slide, steps, x0, y0, cw, ch, per_row, accent, gx=0.2, gy=0.7):
    n = len(steps)
    for i, (num, txt) in enumerate(steps):
        r, c = divmod(i, per_row)
        # serpentine
        if r % 2 == 1:
            c = per_row - 1 - c
        x = x0 + c * (cw + gx)
        y = y0 + r * (ch + gy)
        panel(slide, x, y, cw, ch, alpha=58)
        oval(slide, x + 0.16, y + 0.14, 0.42, 0.42, fill=accent, alpha=22,
             line=accent, lw=1.25, lalpha=90)
        text(slide, x + 0.16, y + 0.14, 0.42, 0.42,
             [[(str(num), 13, accent, True, HEAD_FONT)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.68, y + 0.12, cw - 0.8, ch - 0.2,
             [[(txt, 10.6, TEXT, False)]], anchor=MSO_ANCHOR.MIDDLE, space=1.05)
    return


def slide_automation_intro_health(prs):
    s = new_slide(prs, "bg_health.png")
    brand_bar(s)
    kicker(s, "5. Automation & Artificial Intelligence", accent=BLUE)
    heading(s, "Health Tip Workflow")
    rect(s, 0.9, 1.7, 11.52, 0.58, fill=BLUE, alpha=14, line=BLUE, lw=1.0, lalpha=55)
    icon(s, "gear", 1.02, 1.78, 0.42)
    text(s, 1.6, 1.7, 10.6, 0.58,
         [[("Before each scheduled ride, n8n automatically executes predefined "
            "workflows.", 12.5, TEXT, True, HEAD_FONT)]], anchor=MSO_ANCHOR.MIDDLE)
    steps = [
        (1, "Retrieves participants of upcoming rides"),
        (2, "Reads ride information"),
        (3, "Retrieves rider fitness profiles (if available)"),
        (4, "Generates personalized health advice in Arabic using AI"),
        (5, "Sends the generated recommendation to the backend"),
        (6, "Stores it as a pre_ride_health_tip notification"),
        (7, "Sends push notifications through FCM (if enabled)"),
        (8, "Prevents duplicate notifications within a configured time window"),
    ]
    flow_steps(s, steps, 0.9, 2.55, 5.66, 0.86, per_row=2, accent=BLUE, gx=0.2, gy=0.18)
    footer(s, 12)


def slide_weather_workflow(prs):
    s = new_slide(prs, "bg_weather_clothing.png")
    brand_bar(s)
    kicker(s, "5. Automation & Artificial Intelligence", accent=GREEN)
    heading(s, "Weather & Clothing Workflow")
    steps = [
        (1, "Retrieves ride information and participants"),
        (2, "Obtains ride coordinates and start time"),
        (3, "Requests weather forecasts"),
        (4, "Generates an AI summary (see right)"),
        (5, "Sends the generated advice to the backend"),
        (6, "Stores it as a pre_ride_weather notification"),
        (7, "Optionally sends a push notification through FCM"),
    ]
    x0, y0, cw, ch = 0.9, 1.9, 5.5, 0.6
    for i, (num, txt) in enumerate(steps):
        y = y0 + i * (ch + 0.06)
        panel(s, x0, y, cw, ch, alpha=56)
        oval(s, x0 + 0.14, y + 0.14, 0.42, 0.42, fill=GREEN, alpha=22, line=GREEN, lw=1.25, lalpha=90)
        text(s, x0 + 0.14, y + 0.14, 0.42, 0.42, [[(str(num), 13, GREEN, True, HEAD_FONT)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x0 + 0.66, y, cw - 0.8, ch, [[(txt, 11.2, TEXT, False)]],
             anchor=MSO_ANCHOR.MIDDLE, space=1.02)
    # right: AI summary + note
    x2 = 6.72
    panel(s, x2, 1.95, 5.7, 2.75, alpha=54, accent=GREEN)
    icon_badge(s, "chip", x2 + 0.3, 2.2, 0.66, GREEN)
    text(s, x2 + 1.08, 2.22, 4.4, 0.66, [[("Generated AI Summary Includes", 15, TEXT, True, HEAD_FONT)]],
         anchor=MSO_ANCHOR.MIDDLE)
    subs = [("weather", "Weather conditions"), ("cart", "Recommended clothing"),
            ("shield", "Safety precautions")]
    yy = 3.1
    for ic, t in subs:
        rect(s, x2 + 0.34, yy, 5.0, 0.46, fill=PANEL_HI, alpha=55, line=STROKE, lw=0.75, lalpha=60)
        icon(s, ic, x2 + 0.46, yy + 0.06, 0.34)
        text(s, x2 + 0.94, yy, 4.3, 0.46, [[(t, 12, TEXT, True, HEAD_FONT)]],
             anchor=MSO_ANCHOR.MIDDLE)
        yy += 0.54
    panel(s, x2, 4.9, 5.7, 1.75, alpha=54)
    icon(s, "bell", x2 + 0.3, 5.12, 0.5)
    text(s, x2 + 0.98, 5.1, 4.5, 0.5, [[("Always Accessible In-App", 14, GREEN, True, HEAD_FONT)]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, x2 + 0.34, 5.68, 5.0, 0.9,
         [[("Even when push notifications are disabled, all generated "
            "notifications remain accessible inside the application.", 12, MUTED, False)]],
         space=1.18)
    footer(s, 13)


def slide_road_safety(prs):
    s = new_slide(prs, "bg_road_safety.png")
    brand_bar(s)
    kicker(s, "6. Road Safety & Road Condition Analysis", accent=BLUE)
    heading(s, "Intelligent Road Monitoring  (If Included)")
    text(s, 0.9, 1.68, 11.5, 0.4,
         [[("The platform supports intelligent road monitoring through smartphone "
            "sensors.", 12.5, MUTED, False)]])
    y = 2.15
    # Road tracking mode
    x, w, h = 0.9, 5.66, 2.55
    panel(s, x, y, w, h, alpha=52, accent=GREEN)
    icon_badge(s, "gps", x + 0.28, y + 0.24, 0.64, GREEN)
    text(s, x + 1.04, y + 0.26, w - 1.2, 0.6, [[("Road Tracking Mode", 15.5, TEXT, True, HEAD_FONT)]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.32, y + 1.0, w - 0.6, 0.35, [[("The mobile application collects:", 11.5, MUTED, False)]])
    bullets(s, x + 0.34, y + 1.38, w - 0.66, 0.9, [
        "GPS location", "Accelerometer data", "Gyroscope data",
    ], size=11.5, accent=GREEN, gap=2)
    text(s, x + 0.32, y + h - 0.34, w - 0.6, 0.32,
         [[("The collected information is transmitted to the backend.", 10.6, GREEN, True, HEAD_FONT)]])
    # LSTM classification
    x2 = 6.76
    panel(s, x2, y, w, h, alpha=52, accent=BLUE)
    icon_badge(s, "chip", x2 + 0.28, y + 0.26, 0.64, BLUE)
    text(s, x2 + 1.04, y + 0.28, w - 1.2, 0.6, [[("Deep Learning Road Classification", 14.5, TEXT, True, HEAD_FONT)]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, x2 + 0.32, y + 1.02, w - 0.6, 0.5,
         [[("An LSTM deep learning model classifies road conditions into "
            "categories such as:", 11.2, MUTED, False)]], space=1.1)
    chips = [("road", "Normal road"), ("alert", "Pothole"), ("waveform", "Speed bump")]
    cxp = x2 + 0.34
    for ic, t in chips:
        cwp = 0.55 + len(t) * 0.085
        rect(s, cxp, y + 1.72, cwp, 0.5, fill=PANEL_HI, alpha=60, line=BLUE, lw=0.9, lalpha=55)
        icon(s, ic, cxp + 0.12, y + 1.8, 0.34)
        text(s, cxp + 0.52, y + 1.72, cwp - 0.55, 0.5, [[(t, 10.8, TEXT, True, HEAD_FONT)]],
             anchor=MSO_ANCHOR.MIDDLE)
        cxp += cwp + 0.18
    # bottom: obstacle handling + warning
    y3 = 4.85
    panel(s, 0.9, y3, 7.3, 1.72, alpha=52)
    text(s, 1.15, y3 + 0.18, 6.9, 0.4, [[("When an obstacle is detected:", 13, TEXT, True, HEAD_FONT)]])
    bullets(s, 1.15, y3 + 0.66, 6.8, 1.0, [
        "Its location is stored in the database.",
        "It may be displayed on the map.",
        "It can be used for future safety alerts.",
    ], size=11.5, accent=BLUE, gap=3)
    panel(s, 8.4, y3, 4.02, 1.72, alpha=54, accent=GREEN)
    icon(s, "alert", 8.62, y3 + 0.22, 0.5)
    text(s, 9.2, y3 + 0.2, 3.1, 0.5, [[("Proximity Warning", 13.5, GREEN, True, HEAD_FONT)]],
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 8.64, y3 + 0.78, 3.6, 0.85,
         [[("If a rider approaches an obstacle within a configurable distance "
            "(e.g., 5 meters), the application can issue a warning notification.",
            10.8, MUTED, False)]], space=1.12)
    footer(s, 14)


def slide_outcomes(prs):
    s = new_slide(prs, "bg_outcomes.png")
    brand_bar(s)
    kicker(s, "7. Expected Project Outcomes", accent=GREEN)
    heading(s, "What Ride-ON-X Delivers")
    outcomes = [
        ("bike", "A fully organized cycling experience with rides, events, groups, "
         "and performance tracking.", GREEN),
        ("cart", "A complete e-commerce experience from browsing products to placing "
         "orders and submitting reviews.", BLUE),
        ("chip", "Intelligent pre-ride communication powered by AI, including health, "
         "weather, clothing, and safety recommendations.", GREEN),
        ("bell", "Reliable notifications through both in-app storage and Firebase "
         "Cloud Messaging.", BLUE),
        ("sliders", "Efficient platform management through the Filament Admin Panel, "
         "including products, orders, reviews, coupons, group ride requests, and "
         "platform content management.", GREEN),
    ]
    y = 1.95
    h = 0.9
    for i, (ic, t, acc) in enumerate(outcomes):
        yy = y + i * (h + 0.075)
        panel(s, 0.9, yy, 11.52, h, alpha=50)
        rect(s, 0.9, yy, 0.06, h, fill=acc, radius=False)
        icon_badge(s, ic, 1.12, yy + 0.14, 0.62, acc)
        text(s, 1.98, yy, 10.2, h, [[(t, 13, TEXT, False)]],
             anchor=MSO_ANCHOR.MIDDLE, space=1.1)
    footer(s, 15)


def slide_closing(prs):
    s = new_slide(prs, "bg_closing.png")
    brand_bar(s)
    icon_badge(s, "bike", SW / 2 - 0.45, 1.95, 0.9, GREEN)
    text(s, 0, 3.0, SW, 1.0, [[("Thank You", 52, TEXT, True, HEAD_FONT)]],
         align=PP_ALIGN.CENTER)
    text(s, 0, 4.05, SW, 0.6,
         [[("Ride-ON-X", 20, GREEN, True, HEAD_FONT),
           ("  \u2014  A Comprehensive AI-Powered Cycling Platform", 20, MUTED, False)]],
         align=PP_ALIGN.CENTER)
    # summary chips
    chips = ["Rides & Events", "E-Commerce", "AI Recommendations", "Notifications",
             "Road Safety", "Admin Panel"]
    total_w = sum(0.44 + len(c) * 0.1 for c in chips) + 0.2 * (len(chips) - 1)
    cx = SW / 2 - total_w / 2
    for i, c in enumerate(chips):
        cw = 0.44 + len(c) * 0.1
        acc = GREEN if i % 2 else BLUE
        rect(s, cx, 5.1, cw, 0.46, fill=acc, alpha=22, line=acc, lw=1.1, lalpha=75)
        text(s, cx, 5.1, cw, 0.46, [[(c, 11.5, TEXT, True, HEAD_FONT)]],
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        cx += cw + 0.2
    text(s, 0, 6.3, SW, 0.4,
         [[("Questions & Discussion Welcome", 13, FAINT, True, HEAD_FONT)]],
         align=PP_ALIGN.CENTER)


def build():
    process_backgrounds()
    icons_mod.generate(ICON_DIR)
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    slide_title(prs)
    slide_overview(prs)
    slide_architecture(prs)
    slide_arch_mobile_backend(prs)
    slide_arch_admin_n8n(prs)
    slide_arch_ai_weather_fcm(prs)
    slide_rider_features(prs)
    slide_store(prs)
    slide_coach(prs)
    slide_admin1(prs)
    slide_admin2(prs)
    slide_automation_intro_health(prs)
    slide_weather_workflow(prs)
    slide_road_safety(prs)
    slide_outcomes(prs)
    slide_closing(prs)
    prs.save(OUT_PPTX)
    print("Saved", OUT_PPTX, "with", len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()

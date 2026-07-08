"""Generate a PowerPoint deck styled after the Scholar Chat Flutter app.

Design system extracted from the app source:
  - Primary color:  #37358A  (Color.fromARGB(255, 55, 53, 138))
  - Accent blue:    #2196F3  (Material "Colors.blue", used for sent bubbles)
  - White text on the indigo background
  - "Pacifico" script font for branding / headings
  - Graduation-cap logo (assets/images/scholar.png) on a mint background
  - Rounded corners (20px) and chat-bubble shapes throughout

Run:  python3 presentation/build_scholar_chat_pptx.py
Output: presentation/Scholar_Chat.pptx
"""

import os

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ---------------------------------------------------------------------------
# Palette & typography
# ---------------------------------------------------------------------------
PRIMARY = RGBColor(0x37, 0x35, 0x8A)      # deep indigo
PRIMARY_DARK = RGBColor(0x28, 0x27, 0x66)  # darker indigo for depth
ACCENT = RGBColor(0x21, 0x96, 0xF3)        # material blue (sent bubbles)
MINT = RGBColor(0xDF, 0xF3, 0xEF)          # logo background mint
TEAL = RGBColor(0x7F, 0xD1, 0xC0)          # logo teal cloud
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x2B, 0x2B, 0x3A)           # near-black text on light
MUTED = RGBColor(0xC7, 0xC6, 0xE6)         # muted lavender on indigo

TITLE_FONT = "Pacifico"    # matches the app's branding font
BODY_FONT = "Segoe UI"

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
LOGO = os.path.join(REPO, "assets", "images", "scholar.png")
OUT = os.path.join(HERE, "Scholar_Chat.pptx")

# 16:9 canvas
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------
def add_slide():
    return prs.slides.add_slide(BLANK)


def _no_line(shape):
    shape.line.fill.background()


def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def rect(slide, x, y, w, h, color, line=None, line_w=None):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    if line is None:
        _no_line(sp)
    else:
        sp.line.color.rgb = line
        sp.line.width = line_w or Pt(1)
    sp.shadow.inherit = False
    return sp


def round_rect(slide, x, y, w, h, color, radius=0.14, line=None, line_w=None, shadow=False):
    sp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    if line is None:
        _no_line(sp)
    else:
        sp.line.color.rgb = line
        sp.line.width = line_w or Pt(1.5)
    sp.shadow.inherit = False
    try:
        sp.adjustments[0] = radius
    except (IndexError, ValueError):
        pass
    if shadow:
        _soft_shadow(sp)
    return sp


def oval(slide, x, y, w, h, color, line=None):
    sp = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    if line is None:
        _no_line(sp)
    else:
        sp.line.color.rgb = line
    sp.shadow.inherit = False
    return sp


def _soft_shadow(shape):
    """Add a subtle drop shadow via raw XML."""
    spPr = shape.fill._xPr  # spPr element
    existing = spPr.find(qn('a:effectLst'))
    if existing is not None:
        spPr.remove(existing)
    effect = spPr.makeelement(qn('a:effectLst'), {})
    shadow = effect.makeelement(qn('a:outerShdw'), {
        'blurRad': '90000', 'dist': '38100', 'dir': '5400000', 'rotWithShape': '0'
    })
    clr = shadow.makeelement(qn('a:srgbClr'), {'val': '1E1D45'})
    alpha = clr.makeelement(qn('a:alpha'), {'val': '38000'})
    clr.append(alpha)
    shadow.append(clr)
    effect.append(shadow)
    spPr.append(effect)


def text(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space_after=6, line_spacing=1.0, wrap=True):
    """runs: list of paragraphs; each paragraph is a list of (text, font, size, color, bold) tuples."""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        p.space_before = Pt(0)
        p.line_spacing = line_spacing
        for (t, font, size, color, bold) in para:
            r = p.add_run()
            r.text = t
            r.font.name = font
            r.font.size = Pt(size)
            r.font.color.rgb = color
            r.font.bold = bold
    return tb


def one(t, font, size, color, bold=False):
    return [[(t, font, size, color, bold)]]


# ---------------------------------------------------------------------------
# Decorative motifs
# ---------------------------------------------------------------------------
def chat_bubble(slide, x, y, w, h, color, sent=False):
    """A rounded chat bubble matching the app's bubble corners."""
    shape = MSO_SHAPE.ROUNDED_RECTANGLE
    sp = slide.shapes.add_shape(shape, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    _no_line(sp)
    sp.shadow.inherit = False
    try:
        sp.adjustments[0] = 0.35
    except (IndexError, ValueError):
        pass
    return sp


def decorate_bubbles(slide, on_light=False):
    """Scatter a few faint chat bubbles as background texture."""
    faint_a = RGBColor(0x45, 0x43, 0x9A) if not on_light else RGBColor(0xE7, 0xE7, 0xF6)
    faint_b = RGBColor(0x30, 0x2E, 0x7C) if not on_light else RGBColor(0xEF, 0xF7, 0xF4)
    chat_bubble(slide, Inches(11.55), Inches(5.65), Inches(1.15), Inches(0.55), faint_a)
    chat_bubble(slide, Inches(12.05), Inches(6.35), Inches(0.8), Inches(0.42), faint_b)
    chat_bubble(slide, Inches(0.35), Inches(6.35), Inches(0.95), Inches(0.48), faint_a)


def logo_badge(slide, cx, cy, d):
    """Mint circular badge with the scholar logo centered on it."""
    oval(slide, cx - d / 2, cy - d / 2, d, d, MINT)
    if os.path.exists(LOGO):
        pad = int(d * 0.16)
        slide.shapes.add_picture(LOGO, cx - d / 2 + pad, cy - d / 2 + pad,
                                 width=d - 2 * pad)


def footer(slide, idx, on_light=False):
    color = MUTED if not on_light else RGBColor(0x9A, 0x99, 0xB8)
    text(slide, Inches(0.55), Inches(6.95), Inches(6), Inches(0.4),
         one("Scholar Chat", BODY_FONT, 10, color, bold=True))
    text(slide, Inches(11.9), Inches(6.95), Inches(0.9), Inches(0.4),
         one(f"{idx:02d}", BODY_FONT, 10, color, bold=True), align=PP_ALIGN.RIGHT)


def eyebrow(slide, x, y, label, color=ACCENT):
    """Small accent pill label above a heading."""
    w = Inches(0.42 + 0.108 * len(label))
    pill = round_rect(slide, x, y, w, Inches(0.36), color, radius=0.5)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label.upper()
    r.font.name = BODY_FONT
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = WHITE
    return pill


def section_heading(slide, x, y, title, on_light=True):
    color = INK if on_light else WHITE
    text(slide, x, y, Inches(11), Inches(1.0),
         one(title, TITLE_FONT, 34, color))


# ---------------------------------------------------------------------------
# Slide 1 — Title
# ---------------------------------------------------------------------------
def slide_title():
    s = add_slide()
    bg(s, PRIMARY)
    # depth panel
    rect(s, 0, 0, SW, Inches(0.22), ACCENT)
    decorate_bubbles(s)

    logo_badge(s, SW // 2, Inches(2.15), Inches(2.0))

    text(s, Inches(1), Inches(3.25), Inches(11.333), Inches(1.4),
         one("Scholar Chat", TITLE_FONT, 60, WHITE), align=PP_ALIGN.CENTER)
    text(s, Inches(1), Inches(4.55), Inches(11.333), Inches(0.7),
         one("Welcome to my chat app", TITLE_FONT, 24, TEAL), align=PP_ALIGN.CENTER)
    text(s, Inches(1), Inches(5.45), Inches(11.333), Inches(0.6),
         one("A real-time messaging app built with Flutter & Firebase",
             BODY_FONT, 16, MUTED), align=PP_ALIGN.CENTER)
    return s


# ---------------------------------------------------------------------------
# Slide 2 — Overview
# ---------------------------------------------------------------------------
def slide_overview():
    s = add_slide()
    bg(s, WHITE)
    # left indigo rail
    rect(s, 0, 0, Inches(4.4), SH, PRIMARY)
    decorate_bubbles(s, on_light=False)
    logo_badge(s, Inches(2.2), Inches(2.0), Inches(1.7))
    text(s, Inches(0.4), Inches(3.1), Inches(3.6), Inches(1.0),
         one("Scholar Chat", TITLE_FONT, 30, WHITE), align=PP_ALIGN.CENTER)
    text(s, Inches(0.5), Inches(4.0), Inches(3.4), Inches(2.4),
         one("A clean, focused chat experience for students and study groups — "
             "sign up, log in, and start talking instantly.",
             BODY_FONT, 15, MUTED), align=PP_ALIGN.CENTER, line_spacing=1.2)

    x = Inches(4.95)
    eyebrow(s, x, Inches(0.85), "Overview")
    section_heading(s, x, Inches(1.3), "About the app")
    text(s, x, Inches(2.25), Inches(7.7), Inches(1.4),
         one("Scholar Chat is a lightweight, real-time messaging application. "
             "Users authenticate securely, then exchange messages that sync live "
             "across devices through Cloud Firestore.",
             BODY_FONT, 16, INK), line_spacing=1.25)

    cards = [
        ("Secure sign-in", "Email & password auth powered by Firebase Authentication."),
        ("Real-time chat", "Messages stream instantly and stay ordered by time."),
        ("Cross-platform", "One Flutter codebase for Android, iOS, web & desktop."),
    ]
    cy = Inches(3.95)
    for i, (h, b) in enumerate(cards):
        cx = x + Inches(i * 2.62)
        card = round_rect(s, cx, cy, Inches(2.42), Inches(2.35), MINT, radius=0.10, shadow=True)
        oval(s, cx + Inches(0.28), cy + Inches(0.3), Inches(0.5), Inches(0.5), PRIMARY)
        text(s, cx + Inches(0.34), cy + Inches(0.33), Inches(0.5), Inches(0.5),
             one(str(i + 1), BODY_FONT, 18, WHITE, bold=True), align=PP_ALIGN.CENTER)
        text(s, cx + Inches(0.28), cy + Inches(1.0), Inches(1.9), Inches(0.5),
             one(h, BODY_FONT, 15, PRIMARY, bold=True))
        text(s, cx + Inches(0.28), cy + Inches(1.42), Inches(1.9), Inches(0.9),
             one(b, BODY_FONT, 12, INK), line_spacing=1.12)
    footer(s, 2, on_light=True)
    return s


# ---------------------------------------------------------------------------
# Slide 3 — Features (chat bubbles)
# ---------------------------------------------------------------------------
def slide_features():
    s = add_slide()
    bg(s, PRIMARY)
    rect(s, 0, 0, SW, Inches(0.22), ACCENT)
    eyebrow(s, Inches(0.7), Inches(0.75), "Features", TEAL)
    section_heading(s, Inches(0.7), Inches(1.2), "What you can do", on_light=False)

    feats = [
        ("Create an account", "Register with email & password in seconds.", False),
        ("Log in securely", "Firebase Auth validates every session.", True),
        ("Send messages live", "Type, hit send, and it appears instantly.", False),
        ("See who said what", "Your bubbles and theirs are colour-coded.", True),
        ("Always in order", "Messages sort by timestamp automatically.", False),
        ("Runs everywhere", "Android, iOS, web, macOS, Windows & Linux.", True),
    ]
    top = Inches(2.35)
    bw, bh = Inches(5.75), Inches(1.25)
    gap_x, gap_y = Inches(0.55), Inches(0.35)
    for i, (h, b, sent) in enumerate(feats):
        col = i % 2
        row = i // 2
        x = Inches(0.7) + col * (bw + gap_x)
        y = top + row * (bh + gap_y)
        color = ACCENT if sent else RGBColor(0x4A, 0x48, 0xA6)
        chat_bubble(s, x, y, bw, bh, color)
        text(s, x + Inches(0.4), y + Inches(0.18), bw - Inches(0.8), Inches(0.5),
             one(h, BODY_FONT, 17, WHITE, bold=True))
        text(s, x + Inches(0.4), y + Inches(0.62), bw - Inches(0.8), Inches(0.5),
             one(b, BODY_FONT, 13, RGBColor(0xEA, 0xEA, 0xF7)))
    footer(s, 3)
    return s


# ---------------------------------------------------------------------------
# Slide 4 — Screens mockups
# ---------------------------------------------------------------------------
def phone_frame(slide, x, y, w, h, title):
    round_rect(slide, x - Inches(0.08), y - Inches(0.08),
               w + Inches(0.16), h + Inches(0.16), PRIMARY_DARK, radius=0.12, shadow=True)
    body = round_rect(slide, x, y, w, h, PRIMARY, radius=0.11)
    return body


def slide_screens():
    s = add_slide()
    bg(s, WHITE)
    eyebrow(s, Inches(0.7), Inches(0.6), "Screens")
    section_heading(s, Inches(0.7), Inches(1.05), "Three simple screens")

    labels = ["Login", "Register", "Chat"]
    pw, ph = Inches(3.35), Inches(4.5)
    top = Inches(2.25)
    xs = [Inches(1.15), Inches(4.99), Inches(8.83)]

    for x, label in zip(xs, labels):
        phone_frame(s, x, top, pw, ph, label)
        if label in ("Login", "Register"):
            logo_badge(s, x + pw / 2, top + Inches(0.85), Inches(0.95))
            text(s, x, top + Inches(1.45), pw, Inches(0.5),
                 one("Welcome to my chat app", TITLE_FONT, 13, WHITE),
                 align=PP_ALIGN.CENTER)
            # input fields
            for k in range(2):
                fy = top + Inches(2.15) + k * Inches(0.75)
                round_rect(s, x + Inches(0.4), fy, pw - Inches(0.8), Inches(0.55),
                           WHITE, radius=0.4)
            hint = "Email / Password"
            text(s, x + Inches(0.55), top + Inches(2.24), pw - Inches(1), Inches(0.4),
                 one(hint, BODY_FONT, 11, RGBColor(0x9A, 0x99, 0xB8)))
            text(s, x + Inches(0.55), top + Inches(2.99), pw - Inches(1), Inches(0.4),
                 one("••••••••", BODY_FONT, 11, RGBColor(0x9A, 0x99, 0xB8)))
            # button
            btn = round_rect(s, x + Inches(0.4), top + Inches(3.7),
                             pw - Inches(0.8), Inches(0.55), ACCENT, radius=0.5)
            btn_label = "Log in" if label == "Login" else "Sign Up"
            text(s, x, top + Inches(3.78), pw, Inches(0.4),
                 one(btn_label, BODY_FONT, 13, WHITE, bold=True), align=PP_ALIGN.CENTER)
        else:
            # chat screen: app bar + bubbles
            round_rect(s, x, top, pw, Inches(0.7), PRIMARY_DARK, radius=0.11)
            text(s, x, top + Inches(0.18), pw, Inches(0.4),
                 one("Scholar Chat", TITLE_FONT, 13, WHITE), align=PP_ALIGN.CENTER)
            # received bubble (left, indigo)
            chat_bubble(s, x + Inches(0.35), top + Inches(1.0),
                        Inches(1.9), Inches(0.55), RGBColor(0x4A, 0x48, 0xA6))
            text(s, x + Inches(0.55), top + Inches(1.12), Inches(1.6), Inches(0.4),
                 one("Hi there!", BODY_FONT, 11, WHITE))
            # sent bubble (right, blue)
            chat_bubble(s, x + Inches(1.1), top + Inches(1.75),
                        Inches(1.9), Inches(0.55), ACCENT)
            text(s, x + Inches(1.3), top + Inches(1.87), Inches(1.6), Inches(0.4),
                 one("Hey! Ready?", BODY_FONT, 11, WHITE))
            chat_bubble(s, x + Inches(0.35), top + Inches(2.5),
                        Inches(2.2), Inches(0.55), RGBColor(0x4A, 0x48, 0xA6))
            text(s, x + Inches(0.55), top + Inches(2.62), Inches(1.9), Inches(0.4),
                 one("Let's study 📚", BODY_FONT, 11, WHITE))
            # input bar
            round_rect(s, x + Inches(0.3), top + Inches(3.75),
                       pw - Inches(0.6), Inches(0.55), WHITE, radius=0.5)
            text(s, x + Inches(0.5), top + Inches(3.84), Inches(1.6), Inches(0.4),
                 one("send a masseg", BODY_FONT, 11, RGBColor(0x9A, 0x99, 0xB8)))
            oval(s, x + pw - Inches(0.78), top + Inches(3.83), Inches(0.38), Inches(0.38), ACCENT)

        text(s, x, top + ph + Inches(0.18), pw, Inches(0.4),
             one(label, BODY_FONT, 15, PRIMARY, bold=True), align=PP_ALIGN.CENTER)
    footer(s, 4, on_light=True)
    return s


# ---------------------------------------------------------------------------
# Slide 5 — Tech stack
# ---------------------------------------------------------------------------
def slide_tech():
    s = add_slide()
    bg(s, WHITE)
    rect(s, 0, 0, SW, Inches(0.22), PRIMARY)
    eyebrow(s, Inches(0.7), Inches(0.7), "Tech stack")
    section_heading(s, Inches(0.7), Inches(1.15), "Built with modern tools")

    items = [
        ("Flutter", "Cross-platform UI toolkit — a single Dart codebase for every target."),
        ("Firebase Auth", "Email & password sign-in and secure session management."),
        ("Cloud Firestore", "Real-time NoSQL database streaming messages as they arrive."),
        ("Dart", "Fast, type-safe language powering the app's logic."),
        ("Material Design", "Clean components, theming and the Pacifico brand font."),
        ("Modal Progress HUD", "Smooth loading overlays during auth requests."),
    ]
    top = Inches(2.35)
    cw, ch = Inches(3.85), Inches(1.9)
    gx, gy = Inches(0.28), Inches(0.3)
    for i, (h, b) in enumerate(items):
        col = i % 3
        row = i // 3
        x = Inches(0.7) + col * (cw + gx)
        y = top + row * (ch + gy)
        round_rect(s, x, y, cw, ch, MINT, radius=0.09, shadow=True)
        bar = round_rect(s, x, y, Inches(0.14), ch, PRIMARY if row == 0 else ACCENT, radius=0.5)
        text(s, x + Inches(0.4), y + Inches(0.25), cw - Inches(0.7), Inches(0.5),
             one(h, BODY_FONT, 18, PRIMARY, bold=True))
        text(s, x + Inches(0.4), y + Inches(0.8), cw - Inches(0.7), Inches(1.0),
             one(b, BODY_FONT, 13, INK), line_spacing=1.15)
    footer(s, 5, on_light=True)
    return s


# ---------------------------------------------------------------------------
# Slide 6 — How it works (flow)
# ---------------------------------------------------------------------------
def slide_flow():
    s = add_slide()
    bg(s, PRIMARY)
    rect(s, 0, 0, SW, Inches(0.22), ACCENT)
    eyebrow(s, Inches(0.7), Inches(0.75), "How it works", TEAL)
    section_heading(s, Inches(0.7), Inches(1.2), "From tap to message", on_light=False)

    steps = [
        ("1", "Sign up / Log in", "Firebase Auth verifies the user's email & password."),
        ("2", "Open the chat", "The app subscribes to the Firestore message stream."),
        ("3", "Send a message", "Text is written to Firestore with a timestamp & sender id."),
        ("4", "Live sync", "Every device listening sees the new message instantly."),
    ]
    top = Inches(2.9)
    cw = Inches(2.85)
    gap = Inches(0.35)
    for i, (n, h, b) in enumerate(steps):
        x = Inches(0.7) + i * (cw + gap)
        round_rect(s, x, top, cw, Inches(2.7), RGBColor(0x45, 0x43, 0x9A), radius=0.08)
        oval(s, x + Inches(0.35), top + Inches(0.35), Inches(0.75), Inches(0.75), ACCENT if i % 2 else TEAL)
        text(s, x + Inches(0.35), top + Inches(0.46), Inches(0.75), Inches(0.55),
             one(n, TITLE_FONT, 24, PRIMARY_DARK if i % 2 == 0 else WHITE), align=PP_ALIGN.CENTER)
        text(s, x + Inches(0.35), top + Inches(1.3), cw - Inches(0.7), Inches(0.5),
             one(h, BODY_FONT, 16, WHITE, bold=True))
        text(s, x + Inches(0.35), top + Inches(1.75), cw - Inches(0.7), Inches(0.85),
             one(b, BODY_FONT, 12.5, RGBColor(0xEA, 0xEA, 0xF7)), line_spacing=1.15)
        if i < len(steps) - 1:
            text(s, x + cw + Inches(0.02), top + Inches(1.0), gap, Inches(0.6),
                 one("›", BODY_FONT, 34, TEAL, bold=True), align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
    footer(s, 6)
    return s


# ---------------------------------------------------------------------------
# Slide 7 — Closing
# ---------------------------------------------------------------------------
def slide_closing():
    s = add_slide()
    bg(s, PRIMARY)
    decorate_bubbles(s)
    rect(s, 0, SH - Inches(0.22), SW, Inches(0.22), ACCENT)
    logo_badge(s, SW // 2, Inches(2.35), Inches(1.7))
    text(s, Inches(1), Inches(3.4), Inches(11.333), Inches(1.2),
         one("Thank you!", TITLE_FONT, 52, WHITE), align=PP_ALIGN.CENTER)
    text(s, Inches(1), Inches(4.55), Inches(11.333), Inches(0.6),
         one("Scholar Chat — talk, share and study together.",
             BODY_FONT, 18, TEAL), align=PP_ALIGN.CENTER)
    text(s, Inches(1), Inches(5.35), Inches(11.333), Inches(0.5),
         one("Built with Flutter & Firebase", BODY_FONT, 14, MUTED),
         align=PP_ALIGN.CENTER)
    return s


def main():
    slide_title()
    slide_overview()
    slide_features()
    slide_screens()
    slide_tech()
    slide_flow()
    slide_closing()
    prs.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()

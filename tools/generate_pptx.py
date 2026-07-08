"""Generate a PowerPoint deck styled after the Scholar Chat app.

The look is derived directly from the Flutter source:
  * Primary indigo  -> Color.fromARGB(255, 55, 53, 138)  == #37358A  (lib/const.dart)
  * Accent blue     -> Colors.blue                        == #2196F3  (bubelmasseg.dart)
  * White surfaces / text                                 == #FFFFFF
  * "Pacifico" script font for the wordmark               (pubspec.yaml)
  * Rounded chat bubbles                                  (bubelmasseg.dart)
  * scholar.png logo                                      (assets/images)

Run:  python3 tools/generate_pptx.py
Output: scholar_chat_style.pptx  (in the repo root)
"""

from __future__ import annotations

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

# --- Brand tokens (straight from the app) -----------------------------------
INDIGO = RGBColor(0x37, 0x35, 0x8A)      # Kprimarycolors
INDIGO_DARK = RGBColor(0x28, 0x27, 0x66)
BLUE = RGBColor(0x21, 0x96, 0xF3)        # Colors.blue (sender bubble)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1F, 0x1E, 0x33)
MUTED = RGBColor(0xC9, 0xC8, 0xE8)

HEADING_FONT = "Pacifico"                 # brand wordmark
BODY_FONT = "Segoe UI"                    # clean, widely available fallback

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(REPO_ROOT, "assets", "images", "scholar.png")
OUTPUT = os.path.join(REPO_ROOT, "scholar_chat_style.pptx")

# 16:9 canvas
SLIDE_W = Emu(12192000)
SLIDE_H = Emu(6858000)


def _blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def _fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def _bg(slide, color):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    _fill(rect, color)
    rect.shadow.inherit = False
    # push background to the very back
    slide.shapes._spTree.remove(rect._element)
    slide.shapes._spTree.insert(2, rect._element)
    return rect


def _text(slide, left, top, width, height, runs, *, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, space_after=6):
    """runs = list of paragraphs; each paragraph is a list of (text, dict) tuples."""
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        for text, style in para:
            r = p.add_run()
            r.text = text
            f = r.font
            f.name = style.get("font", BODY_FONT)
            f.size = Pt(style.get("size", 18))
            f.bold = style.get("bold", False)
            f.italic = style.get("italic", False)
            f.color.rgb = style.get("color", WHITE)
    return box


def _bubble(slide, left, top, width, height, color, text, *, sender=False):
    """A rounded chat bubble echoing bubelmasseg.dart."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    _fill(shape, color)
    shape.shadow.inherit = False
    try:
        shape.adjustments[0] = 0.32
    except (IndexError, KeyError):
        pass
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(12)
    tf.margin_right = Pt(12)
    tf.margin_top = Pt(8)
    tf.margin_bottom = Pt(8)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = text
    r.font.name = BODY_FONT
    r.font.size = Pt(16)
    r.font.color.rgb = WHITE
    return shape


def _swatch(slide, left, top, color, name, hexcode):
    size = Emu(1050000)
    chip = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, size, size)
    _fill(chip, color)
    chip.shadow.inherit = False
    _text(slide, left, top + size + Emu(60000), size + Emu(600000), Emu(700000),
          [[(name, {"font": BODY_FONT, "size": 14, "bold": True, "color": INK})],
           [(hexcode, {"font": BODY_FONT, "size": 12, "color": INDIGO})]])


# --- Slides -----------------------------------------------------------------

def slide_title(prs):
    s = _blank(prs)
    _bg(s, INDIGO)
    # decorative accent bar
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Emu(6250000), SLIDE_W, Emu(120000))
    _fill(bar, BLUE)
    bar.shadow.inherit = False
    if os.path.exists(LOGO):
        s.shapes.add_picture(LOGO, Emu(5450000), Emu(1250000), height=Emu(1300000))
    _text(s, Emu(1000000), Emu(2750000), Emu(10192000), Emu(1200000),
          [[("Scholar Chat", {"font": HEADING_FONT, "size": 60, "color": WHITE})]],
          align=PP_ALIGN.CENTER)
    _text(s, Emu(1000000), Emu(4050000), Emu(10192000), Emu(700000),
          [[("Welcome to my chat app", {"font": BODY_FONT, "size": 22, "color": MUTED})]],
          align=PP_ALIGN.CENTER)


def slide_brand(prs):
    s = _blank(prs)
    _bg(s, WHITE)
    _text(s, Emu(700000), Emu(500000), Emu(10000000), Emu(900000),
          [[("Brand Style", {"font": HEADING_FONT, "size": 40, "color": INDIGO})]])
    _text(s, Emu(720000), Emu(1450000), Emu(10000000), Emu(600000),
          [[("Colors", {"font": BODY_FONT, "size": 20, "bold": True, "color": INK})]])
    _swatch(s, Emu(720000), Emu(2100000), INDIGO, "Primary Indigo", "#37358A")
    _swatch(s, Emu(2100000), Emu(2100000), BLUE, "Accent Blue", "#2196F3")
    _swatch(s, Emu(3480000), Emu(2100000), INK, "Ink", "#1F1E33")
    chip = _swatch  # noqa: F841
    # white swatch needs a border to be visible
    wl, wt, wsz = Emu(4860000), Emu(2100000), Emu(1050000)
    white_chip = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, wl, wt, wsz, wsz)
    white_chip.fill.solid()
    white_chip.fill.fore_color.rgb = WHITE
    white_chip.line.color.rgb = MUTED
    white_chip.shadow.inherit = False
    _text(s, wl, wt + wsz + Emu(60000), wsz + Emu(600000), Emu(700000),
          [[("Surface", {"font": BODY_FONT, "size": 14, "bold": True, "color": INK})],
           [("#FFFFFF", {"font": BODY_FONT, "size": 12, "color": INDIGO})]])

    _text(s, Emu(720000), Emu(4000000), Emu(10000000), Emu(600000),
          [[("Typography", {"font": BODY_FONT, "size": 20, "bold": True, "color": INK})]])
    _text(s, Emu(720000), Emu(4650000), Emu(10500000), Emu(1600000),
          [[("Pacifico", {"font": HEADING_FONT, "size": 34, "color": INDIGO}),
            ("  - headings & wordmark", {"font": BODY_FONT, "size": 18, "color": INK})],
           [("Segoe UI", {"font": BODY_FONT, "size": 26, "bold": True, "color": INK}),
            ("  - body copy & UI labels", {"font": BODY_FONT, "size": 18, "color": INK})]],
          space_after=10)


def slide_bubbles(prs):
    s = _blank(prs)
    _bg(s, INDIGO)
    _text(s, Emu(700000), Emu(450000), Emu(10000000), Emu(900000),
          [[("The Chat Motif", {"font": HEADING_FONT, "size": 38, "color": WHITE})]])
    _text(s, Emu(720000), Emu(1400000), Emu(10500000), Emu(600000),
          [[("Rounded bubbles: indigo for received, blue for sent.",
             {"font": BODY_FONT, "size": 18, "color": MUTED})]])
    # received bubble (left, indigo-dark so it reads on indigo bg)
    _bubble(s, Emu(720000), Emu(2250000), Emu(4600000), Emu(750000), INDIGO_DARK,
            "Hi! Ready to study together?")
    # sent bubble (right, blue)
    _bubble(s, Emu(6800000), Emu(3250000), Emu(4600000), Emu(750000), BLUE,
            "Absolutely - let's start now.")
    _bubble(s, Emu(720000), Emu(4250000), Emu(4600000), Emu(750000), INDIGO_DARK,
            "Sharing my notes in a sec.")
    _bubble(s, Emu(6800000), Emu(5250000), Emu(4600000), Emu(750000), BLUE,
            "Thanks, you're the best!")


def slide_content(prs):
    s = _blank(prs)
    _bg(s, WHITE)
    # left indigo rail
    rail = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Emu(220000), SLIDE_H)
    _fill(rail, INDIGO)
    rail.shadow.inherit = False
    _text(s, Emu(700000), Emu(500000), Emu(10500000), Emu(900000),
          [[("How It Works", {"font": HEADING_FONT, "size": 40, "color": INDIGO})]])
    points = [
        ("Sign up & sign in", "Firebase Auth handles secure email/password login."),
        ("Real-time messaging", "Cloud Firestore streams messages instantly."),
        ("Clean, friendly UI", "Indigo canvas, white cards, playful Pacifico wordmark."),
    ]
    top = 1650000
    for i, (head, body) in enumerate(points):
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(760000), Emu(top + 40000),
                                 Emu(360000), Emu(360000))
        _fill(dot, BLUE if i % 2 else INDIGO)
        dot.shadow.inherit = False
        dtf = dot.text_frame
        dtf.vertical_anchor = MSO_ANCHOR.MIDDLE
        dp = dtf.paragraphs[0]
        dp.alignment = PP_ALIGN.CENTER
        dr = dp.add_run()
        dr.text = str(i + 1)
        dr.font.name = BODY_FONT
        dr.font.bold = True
        dr.font.size = Pt(16)
        dr.font.color.rgb = WHITE
        _text(s, Emu(1350000), Emu(top), Emu(10200000), Emu(1200000),
              [[(head, {"font": BODY_FONT, "size": 22, "bold": True, "color": INK})],
               [(body, {"font": BODY_FONT, "size": 17, "color": INDIGO})]],
              space_after=4)
        top += 1450000


def slide_closing(prs):
    s = _blank(prs)
    _bg(s, INDIGO)
    if os.path.exists(LOGO):
        s.shapes.add_picture(LOGO, Emu(5596000), Emu(2050000), height=Emu(1000000))
    _text(s, Emu(1000000), Emu(3250000), Emu(10192000), Emu(1000000),
          [[("Thank you", {"font": HEADING_FONT, "size": 52, "color": WHITE})]],
          align=PP_ALIGN.CENTER)
    _text(s, Emu(1000000), Emu(4350000), Emu(10192000), Emu(600000),
          [[("Scholar Chat", {"font": BODY_FONT, "size": 20, "color": MUTED})]],
          align=PP_ALIGN.CENTER)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Emu(6620000), SLIDE_W, Emu(120000))
    _fill(bar, BLUE)
    bar.shadow.inherit = False


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    slide_title(prs)
    slide_brand(prs)
    slide_bubbles(prs)
    slide_content(prs)
    slide_closing(prs)
    prs.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()

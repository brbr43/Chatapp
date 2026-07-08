"""
Builds the Ride-ON-X project presentation (.pptx).

Run `preprocess_images.py` first to generate the processed background /
icon assets this script consumes from /tmp/ride_on_x_build.
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from pptx.shapes.freeform import FreeformBuilder
from copy import deepcopy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD_DIR = "/tmp/ride_on_x_build"
BG_DIR = os.path.join(BUILD_DIR, "backgrounds")
ICON_DIR = os.path.join(BUILD_DIR, "icons")
OUT_PATH = os.path.join(ROOT, "Ride-ON-X-Presentation.pptx")

# ---------------------------------------------------------------- palette --
NAVY_BG = RGBColor(0x07, 0x0B, 0x12)
PANEL = RGBColor(0x0E, 0x15, 0x1F)
BLUE = RGBColor(0x3D, 0xA9, 0xFC)
BLUE_DEEP = RGBColor(0x1E, 0x6F, 0xC9)
GREEN = RGBColor(0x2E, 0xD9, 0xA6)
GREEN_DEEP = RGBColor(0x1B, 0x9B, 0x78)
WHITE = RGBColor(0xF5, 0xF8, 0xFB)
GRAY = RGBColor(0xB9, 0xC4, 0xD0)
GRAY_DIM = RGBColor(0x83, 0x93, 0xA3)
LINE = RGBColor(0x27, 0x34, 0x42)

FONT_TITLE = "Segoe UI Semibold"
FONT_BODY = "Segoe UI"
FONT_LIGHT = "Segoe UI Light"

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5

prs = Presentation()
prs.slide_width = Inches(SLIDE_W_IN)
prs.slide_height = Inches(SLIDE_H_IN)
BLANK = prs.slide_layouts[6]


def accent_color(name):
    return BLUE if name == "blue" else GREEN


def accent_deep(name):
    return BLUE_DEEP if name == "blue" else GREEN_DEEP


# ------------------------------------------------------------- primitives --

def new_slide():
    return prs.slides.add_slide(BLANK)


def set_no_line(shape):
    shape.line.fill.background()


def solid_fill(shape, color, alpha=None):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if alpha is not None:
        _set_alpha(shape.fill.fore_color, alpha)


def _set_alpha(color_format, pct):
    """pct: 0-100 opacity."""
    srgb = color_format._xFill.find(qn('a:srgbClr'))
    if srgb is None:
        return
    for tag in ('a:alpha',):
        existing = srgb.find(qn(tag))
        if existing is not None:
            srgb.remove(existing)
    alpha_el = srgb.makeelement(qn('a:alpha'), {'val': str(int(pct * 1000))})
    srgb.append(alpha_el)


def add_background(slide, bg_key, variant):
    path = os.path.join(BG_DIR, f"{bg_key}__{variant}.jpg")
    pic = slide.shapes.add_picture(path, 0, 0, width=prs.slide_width, height=prs.slide_height)
    slide.shapes._spTree.remove(pic._element)
    slide.shapes._spTree.insert(2, pic._element)
    return pic


def add_rect(slide, x, y, w, h, color, alpha=None, line_color=None, line_w=None, shape=MSO_SHAPE.RECTANGLE):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if color is None:
        shp.fill.background()
    else:
        solid_fill(shp, color, alpha)
    if line_color is None:
        set_no_line(shp)
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_w or 1)
    return shp


def add_text(slide, x, y, w, h, text, size, color, font=FONT_BODY, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None, italic=False,
             letter_spacing=None, line_spacing=1.0, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.name = font
    r.font.bold = bold
    r.font.italic = italic
    return tb


def add_kicker(slide, x, y, text, accent, w=6.0):
    dash = add_rect(slide, x, y + 0.09, 0.34, 0.045, accent_color(accent))
    add_text(slide, x + 0.46, y - 0.04, w, 0.4, text.upper(), 13, accent_color(accent),
              font=FONT_BODY, bold=True)


def add_footer(slide, index, section_label, accent):
    y = SLIDE_H_IN - 0.46
    add_rect(slide, 0.6, y, SLIDE_W_IN - 1.2, 0.012, LINE)
    add_text(slide, 0.6, y + 0.06, 4.0, 0.3, "RIDE-ON-X", 10.5, GRAY_DIM, bold=True, font=FONT_BODY)
    add_text(slide, SLIDE_W_IN / 2 - 2.5, y + 0.06, 5.0, 0.3, section_label.upper(), 10, GRAY_DIM,
              align=PP_ALIGN.CENTER, font=FONT_BODY)
    add_text(slide, SLIDE_W_IN - 1.6, y + 0.06, 1.0, 0.3, f"{index:02d}", 10.5, accent_color(accent),
              align=PP_ALIGN.RIGHT, bold=True, font=FONT_BODY)


def add_icon_badge(slide, icon_key, x, y, size, accent, ring=True):
    if ring:
        ring_shape = add_rect(slide, x - 0.06, y - 0.06, size + 0.12, size + 0.12, None,
                                line_color=accent_color(accent), line_w=1.25,
                                shape=MSO_SHAPE.OVAL)
    badge = add_rect(slide, x, y, size, size, PANEL, alpha=72, shape=MSO_SHAPE.OVAL)
    badge.line.color.rgb = accent_color(accent)
    badge.line.width = Pt(0.75)
    pad = size * 0.24
    icon_path = os.path.join(ICON_DIR, f"{icon_key}.png")
    slide.shapes.add_picture(icon_path, Inches(x + pad / 2), Inches(y + pad / 2),
                               width=Inches(size - pad), height=Inches(size - pad))


def bullet_paragraph(tf, text, accent, first, size=15.5, color=GRAY, bold_lead=False,
                      indent=False, marker="\u25B8"):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(11)
    p.line_spacing = 1.12
    if indent:
        p.level = 1
    r1 = p.add_run()
    r1.text = f"{marker}  "
    r1.font.size = Pt(size)
    r1.font.color.rgb = accent_color(accent)
    r1.font.bold = True
    r1.font.name = FONT_BODY
    r2 = p.add_run()
    r2.text = text
    r2.font.size = Pt(size)
    r2.font.color.rgb = color
    r2.font.name = FONT_BODY
    r2.font.bold = bold_lead
    return p


def add_bullets_block(slide, x, y, w, h, bullets, accent, size=15.5, lead=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    if lead:
        p = tf.paragraphs[0]
        p.space_after = Pt(10)
        p.line_spacing = 1.15
        r = p.add_run()
        r.text = lead
        r.font.size = Pt(size + 1)
        r.font.italic = True
        r.font.color.rgb = WHITE
        r.font.name = FONT_BODY
        first = False
    for item in bullets:
        bullet_paragraph(tf, item, accent, first, size=size)
        first = False
    return tb


# ---------------------------------------------------------------- slides --

def title_slide(data):
    slide = new_slide()
    add_background(slide, data["bg"], "title")
    add_rect(slide, 0, 0, SLIDE_W_IN, SLIDE_H_IN, NAVY_BG, alpha=8)

    add_rect(slide, 0.9, 2.35, 0.62, 0.062, BLUE)
    add_rect(slide, 1.56, 2.35, 0.30, 0.062, GREEN)
    add_text(slide, 0.9, 2.55, 10.0, 0.5, "SMART CYCLING PLATFORM  ·  MOBILE APP + AI", 15, GRAY,
              bold=True, font=FONT_BODY)

    add_text(slide, 0.85, 2.95, 11.2, 1.7, "RIDE-ON-X", 84, WHITE, font=FONT_TITLE, bold=True)

    add_text(slide, 0.9, 4.55, 10.6, 0.6,
              "Mobile App  ·  Laravel Backend  ·  Filament Admin  ·  n8n Automation  ·  AI-Powered Services",
              17, GRAY, font=FONT_BODY)

    add_rect(slide, 0.9, 5.35, 0.9, 0.02, LINE)
    add_text(slide, 0.9, 5.55, 9.0, 0.4, "PROJECT PRESENTATION", 13, BLUE, bold=True, font=FONT_BODY)

    for i, (icon, label) in enumerate([
        ("icon_bicycle", "Cycling"), ("icon_ai", "Artificial Intelligence"),
        ("icon_gps", "GPS & Safety"), ("icon_cart", "E-Commerce")
    ]):
        bx = 0.9 + i * 2.75
        add_icon_badge(slide, icon, bx, 6.15, 0.62, "blue" if i % 2 == 0 else "green", ring=False)
        add_text(slide, bx + 0.78, 6.28, 2.0, 0.4, label, 12.5, GRAY, font=FONT_BODY)
    return slide


def agenda_slide(data):
    slide = new_slide()
    add_background(slide, data["bg"], "content")
    add_kicker(slide, 0.9, 0.62, "Presentation Roadmap", "blue")
    add_text(slide, 0.85, 0.92, 9.0, 0.9, "Agenda", 42, WHITE, font=FONT_TITLE, bold=True)

    items = data["items"]
    col_w = 5.55
    row_h = 0.98
    for i, (icon, title, accent) in enumerate(items):
        col = i // 4
        row = i % 4
        x = 0.9 + col * (col_w + 0.5)
        y = 2.05 + row * row_h
        add_rect(slide, x, y, col_w, row_h - 0.2, PANEL, alpha=48, line_color=LINE, line_w=0.75)
        add_text(slide, x + 0.22, y + 0.09, 0.7, 0.6, f"{i+1:02d}", 22, accent_color(accent),
                  bold=True, font=FONT_TITLE)
        add_icon_badge(slide, icon, x + 0.95, y + 0.06, 0.58, accent, ring=False)
        add_text(slide, x + 1.7, y + 0.15, col_w - 1.9, 0.5, title, 15.5, WHITE, bold=True, font=FONT_BODY)
    add_footer(slide, data["index"], "Overview", "blue")
    return slide


def overview_slide(data):
    slide = new_slide()
    add_background(slide, data["bg"], "content")
    add_kicker(slide, 0.9, 0.62, "Project Overview", data["accent"])
    add_text(slide, 0.85, 0.92, 8.5, 1.1, data["title"], 38, WHITE, font=FONT_TITLE, bold=True)

    add_text(slide, 0.9, 2.0, 10.7, 1.9, data["paragraph"], 16, GRAY, font=FONT_BODY, line_spacing=1.32)

    tags = data["tags"]
    ty = 4.55
    tx = 0.9
    for i, (icon, label, accent) in enumerate(tags):
        if i == 3:
            ty += 0.95
            tx = 0.9
        w = 2.95
        add_rect(slide, tx, ty, w, 0.75, PANEL, alpha=55, line_color=LINE, line_w=0.75)
        add_icon_badge(slide, icon, tx + 0.14, ty + 0.11, 0.52, accent, ring=False)
        add_text(slide, tx + 0.78, ty + 0.03, w - 0.9, 0.7, label, 12.5, WHITE, bold=True,
                  font=FONT_BODY, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.05)
        tx += w + 0.18
    add_footer(slide, data["index"], "Overview", data["accent"])
    return slide


def divider_slide(data):
    slide = new_slide()
    add_background(slide, data["bg"], "divider")
    accent = data["accent"]
    add_text(slide, 0.9, 2.55, 3.2, 1.6, data["number"], 110, RGBColor(0x22, 0x2C, 0x38),
              font=FONT_TITLE, bold=True)
    add_rect(slide, 0.95, 3.85, 0.9, 0.07, accent_color(accent))

    title = data["title"]
    # Rough estimate of wrapped line count at this font/box width so the
    # subtitle never collides with a two-line section title.
    chars_per_line = 34
    title_lines = max(1, -(-len(title) // chars_per_line))
    title_h = title_lines * 0.72

    add_text(slide, 0.9, 4.05, 10.8, title_h + 0.15, title, 44, WHITE, font=FONT_TITLE, bold=True,
              line_spacing=1.05)
    if data.get("subtitle"):
        subtitle_y = 4.05 + title_h + 0.28
        add_text(slide, 0.92, subtitle_y, 10.2, 0.8, data["subtitle"], 16, GRAY, font=FONT_BODY,
                  line_spacing=1.3)
    add_text(slide, 0.9, 0.65, 6.0, 0.4, f"SECTION {data['number']}", 13.5, accent_color(accent),
              bold=True, font=FONT_BODY)
    return slide


def content_slide(data):
    slide = new_slide()
    accent = data["accent"]
    add_background(slide, data["bg"], "content")

    add_kicker(slide, 0.9, 0.6, data.get("kicker", ""), accent)
    add_text(slide, 0.85, 0.92, 7.6, 1.1, data["title"], 33, WHITE, font=FONT_TITLE, bold=True)

    if data.get("icon"):
        add_icon_badge(slide, data["icon"], 10.85, 0.55, 1.15, accent)

    body_top = 2.15
    body_w = 7.15 if data.get("icon") else 8.6

    columns = data.get("columns", 1)
    bullets = data["bullets"]
    lead = data.get("lead")

    if columns == 2:
        half = (len(bullets) + 1) // 2
        col_w = (body_w - 0.5) / 2
        add_bullets_block(slide, 0.9, body_top, col_w, 4.6, bullets[:half], accent, lead=lead)
        add_bullets_block(slide, 0.9 + col_w + 0.5, body_top, col_w, 4.6, bullets[half:], accent)
    else:
        add_bullets_block(slide, 0.9, body_top, body_w, 4.6, bullets, accent, lead=lead)

    if data.get("note"):
        ny = 6.15 if not data.get("note_y") else data["note_y"]
        add_rect(slide, 0.9, ny, body_w, 0.62, PANEL, alpha=60, line_color=accent_color(accent), line_w=1.0)
        add_text(slide, 1.12, ny + 0.09, body_w - 0.4, 0.5, data["note"], 12.5, WHITE, italic=True,
                  font=FONT_BODY, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.1)

    add_footer(slide, data["index"], data.get("section_label", ""), accent)
    return slide


def steps_slide(data):
    """Numbered process-flow layout for the automation workflow slides."""
    slide = new_slide()
    accent = data["accent"]
    add_background(slide, data["bg"], "content")

    add_kicker(slide, 0.9, 0.6, data.get("kicker", ""), accent)
    add_text(slide, 0.85, 0.92, 8.2, 1.0, data["title"], 32, WHITE, font=FONT_TITLE, bold=True)
    if data.get("icon"):
        add_icon_badge(slide, data["icon"], 10.85, 0.55, 1.15, accent)

    if data.get("lead"):
        add_text(slide, 0.9, 1.85, 8.4, 0.5, data["lead"], 14.5, GRAY, italic=True, font=FONT_BODY)

    steps = data["steps"]
    n = len(steps)
    half = (n + 1) // 2
    col_w = 5.55
    row_h = 0.86
    top = 2.5
    for i, step in enumerate(steps):
        col = 0 if i < half else 1
        row = i if col == 0 else i - half
        x = 0.9 + col * (col_w + 0.5)
        y = top + row * row_h
        add_rect(slide, x, y, 0.5, 0.5, None, line_color=accent_color(accent), line_w=1.25,
                  shape=MSO_SHAPE.OVAL)
        add_text(slide, x, y + 0.02, 0.5, 0.46, str(i + 1), 15, accent_color(accent), bold=True,
                  font=FONT_TITLE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.68, y - 0.02, col_w - 0.68, 0.72, step, 13.5, GRAY, font=FONT_BODY,
                  anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08)

    if data.get("note"):
        ny = top + half * row_h + 0.12
        w = col_w * 2 + 0.5
        add_rect(slide, 0.9, ny, w, 0.6, PANEL, alpha=60, line_color=accent_color(accent), line_w=1.0)
        add_text(slide, 1.12, ny + 0.08, w - 0.4, 0.46, data["note"], 12.5, WHITE, italic=True,
                  font=FONT_BODY, anchor=MSO_ANCHOR.MIDDLE)

    add_footer(slide, data["index"], data.get("section_label", ""), accent)
    return slide


def diagram_slide(data):
    slide = new_slide()
    accent = data["accent"]
    add_background(slide, data["bg"], "content")
    add_kicker(slide, 0.9, 0.6, data.get("kicker", ""), accent)
    add_text(slide, 0.85, 0.92, 10.0, 1.0, data["title"], 32, WHITE, font=FONT_TITLE, bold=True)

    nodes = data["nodes"]  # list of rows; each row is list of (icon, label, accent)
    n_rows = len(nodes)
    top, bottom = 2.15, 6.55
    box_h = 0.86
    row_gap = (bottom - top - n_rows * box_h) / max(1, n_rows - 1)
    row_y = [top + r * (box_h + row_gap) for r in range(n_rows)]

    for r, row in enumerate(nodes):
        n = len(row)
        total_w = 11.5
        box_w = (total_w - (n - 1) * 0.35) / n
        start_x = 0.9 + (total_w - (n * box_w + (n - 1) * 0.35)) / 2
        for c, (icon, label, acc) in enumerate(row):
            x = start_x + c * (box_w + 0.35)
            y = row_y[r]
            add_rect(slide, x, y, box_w, box_h, PANEL, alpha=62, line_color=accent_color(acc), line_w=1.1,
                      shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            icon_size = min(0.5, box_h - 0.28)
            add_icon_badge(slide, icon, x + 0.14, y + (box_h - icon_size) / 2, icon_size, acc, ring=False)
            label_size = 11.5 if n >= 3 else 13
            add_text(slide, x + 0.14 + icon_size + 0.14, y, box_w - (0.28 + icon_size + 0.14), box_h,
                      label, label_size, WHITE, bold=True,
                      font=FONT_BODY, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.02)
        if r < len(nodes) - 1:
            cx = 0.9 + total_w / 2
            connector = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(cx), Inches(row_y[r] + box_h),
                                                     Inches(cx), Inches(row_y[r + 1]))
            connector.line.color.rgb = accent_color(accent)
            connector.line.width = Pt(1.75)
    add_footer(slide, data["index"], data.get("section_label", ""), accent)
    return slide


def grid_slide(data):
    """Icon-card grid used for the Expected Outcomes slide."""
    slide = new_slide()
    accent = data["accent"]
    add_background(slide, data["bg"], "content")
    add_kicker(slide, 0.9, 0.6, data.get("kicker", ""), accent)
    add_text(slide, 0.85, 0.92, 9.5, 1.0, data["title"], 32, WHITE, font=FONT_TITLE, bold=True)
    if data.get("lead"):
        add_text(slide, 0.9, 1.78, 10.6, 0.5, data["lead"], 14.5, GRAY, italic=True, font=FONT_BODY)

    items = data["items"]
    cols = 2
    col_w = 5.65
    row_h = 1.28
    top = 2.55
    for i, (icon, text, acc) in enumerate(items):
        col = i % cols
        row = i // cols
        x = 0.9 + col * (col_w + 0.35)
        y = top + row * row_h
        add_rect(slide, x, y, col_w, row_h - 0.18, PANEL, alpha=55, line_color=LINE, line_w=0.75)
        add_icon_badge(slide, icon, x + 0.18, y + 0.16, 0.62, acc, ring=False)
        add_text(slide, x + 0.95, y + 0.1, col_w - 1.15, row_h - 0.35, text, 12.5, GRAY, font=FONT_BODY,
                  anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.1)
    add_footer(slide, data["index"], data.get("section_label", ""), accent)
    return slide


def closing_slide(data):
    slide = new_slide()
    add_background(slide, data["bg"], "title")
    add_rect(slide, 0, 0, SLIDE_W_IN, SLIDE_H_IN, NAVY_BG, alpha=10)
    add_rect(slide, 0.9, 2.85, 0.62, 0.062, GREEN)
    add_rect(slide, 1.56, 2.85, 0.30, 0.062, BLUE)
    add_text(slide, 0.9, 3.05, 10.0, 1.3, "Thank You", 62, WHITE, font=FONT_TITLE, bold=True)
    add_text(slide, 0.92, 4.05, 10.0, 0.6, "Questions & Discussion", 20, GRAY, font=FONT_BODY)
    add_rect(slide, 0.9, 4.85, 0.9, 0.02, LINE)
    add_text(slide, 0.9, 5.05, 9.0, 0.4, "RIDE-ON-X  ·  SMART CYCLING PLATFORM", 13, BLUE, bold=True,
              font=FONT_BODY)
    return slide


BUILDERS = {
    "title": title_slide,
    "agenda": agenda_slide,
    "overview": overview_slide,
    "divider": divider_slide,
    "content": content_slide,
    "steps": steps_slide,
    "diagram": diagram_slide,
    "grid": grid_slide,
    "closing": closing_slide,
}


def build(slides_data):
    for i, data in enumerate(slides_data):
        data["index"] = i
        BUILDERS[data["type"]](data)


if __name__ == "__main__":
    from slides_content import SLIDES
    build(SLIDES)
    prs.save(OUT_PATH)
    print(f"Saved {OUT_PATH} with {len(SLIDES)} slides")

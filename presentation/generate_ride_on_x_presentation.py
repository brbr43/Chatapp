from __future__ import annotations

from math import cos, pi, sin
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFilter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"
OUTPUT_FILE = ROOT / "Ride-ON-X-Presentation.pptx"
WIDTH, HEIGHT = 1600, 900
SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

BG_TOP = (6, 10, 25)
BG_BOTTOM = (1, 5, 14)
BLUE = (44, 150, 255)
GREEN = (31, 210, 155)
MINT = (95, 239, 199)
TEXT = RGBColor(240, 247, 255)
TEXT_MUTED = RGBColor(177, 196, 221)
PANEL_FILL = RGBColor(9, 16, 31)
PANEL_BORDER = RGBColor(85, 143, 222)
GREEN_RGB = RGBColor(*GREEN)
BLUE_RGB = RGBColor(*BLUE)
DARK_RGB = RGBColor(5, 9, 20)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def blend(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(lerp(v1, v2, t)) for v1, v2 in zip(c1, c2))


def gradient_image(
    size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]
) -> Image.Image:
    img = Image.new("RGBA", size, top + (255,))
    px = img.load()
    width, height = size
    for y in range(height):
        tone = blend(top, bottom, y / max(1, height - 1))
        for x in range(width):
            px[x, y] = tone + (255,)
    return img


def add_glow(
    base: Image.Image,
    center: tuple[int, int],
    radius: int,
    color: tuple[int, int, int],
    alpha: int,
) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx, cy = center
    draw.ellipse(
        (cx - radius, cy - radius, cx + radius, cy + radius),
        fill=color + (alpha,),
    )
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius // 2)))


def add_grid(base: Image.Image, step: int = 80, opacity: int = 24) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for x in range(0, WIDTH, step):
        draw.line((x, 0, x, HEIGHT), fill=(80, 125, 180, opacity), width=1)
    for y in range(0, HEIGHT, step):
        draw.line((0, y, WIDTH, y), fill=(80, 125, 180, opacity), width=1)
    base.alpha_composite(layer)


def add_diagonal_lines(base: Image.Image, opacity: int = 20) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for offset in range(-HEIGHT, WIDTH, 120):
        draw.line((offset, 0, offset + HEIGHT, HEIGHT), fill=(80, 120, 180, opacity), width=1)
    base.alpha_composite(layer)


def add_road(base: Image.Image, center_shift: int = 0) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    road = [
        (WIDTH * 0.16 + center_shift, HEIGHT),
        (WIDTH * 0.84 + center_shift, HEIGHT),
        (WIDTH * 0.60 + center_shift, HEIGHT * 0.40),
        (WIDTH * 0.40 + center_shift, HEIGHT * 0.40),
    ]
    draw.polygon(road, fill=(18, 24, 34, 220))
    shoulder_left = [
        (WIDTH * 0.12 + center_shift, HEIGHT),
        (WIDTH * 0.16 + center_shift, HEIGHT),
        (WIDTH * 0.40 + center_shift, HEIGHT * 0.40),
        (WIDTH * 0.36 + center_shift, HEIGHT * 0.40),
    ]
    shoulder_right = [
        (WIDTH * 0.84 + center_shift, HEIGHT),
        (WIDTH * 0.88 + center_shift, HEIGHT),
        (WIDTH * 0.64 + center_shift, HEIGHT * 0.40),
        (WIDTH * 0.60 + center_shift, HEIGHT * 0.40),
    ]
    draw.polygon(shoulder_left, fill=(23, 31, 45, 220))
    draw.polygon(shoulder_right, fill=(23, 31, 45, 220))
    for i in range(7):
        y1 = HEIGHT - i * 85
        y2 = y1 - 45
        taper = i * 18
        draw.line(
            (
                WIDTH * 0.50 + center_shift,
                y1,
                WIDTH * 0.50 + center_shift + taper * 0.08,
                max(y2, HEIGHT * 0.44),
            ),
            fill=(236, 247, 255, 150),
            width=max(2, 8 - i),
        )
    base.alpha_composite(layer)


def draw_bicycle(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    scale: float,
    stroke: tuple[int, int, int, int],
) -> None:
    wheel_r = 42 * scale
    left = (x, y)
    right = (x + 155 * scale, y)
    for cx, cy in (left, right):
        draw.ellipse((cx - wheel_r, cy - wheel_r, cx + wheel_r, cy + wheel_r), outline=stroke, width=int(5 * scale))
    top = (x + 78 * scale, y - 58 * scale)
    seat = (x + 58 * scale, y - 65 * scale)
    handle = (x + 132 * scale, y - 74 * scale)
    draw.line((left, top, right, top, left), fill=stroke, width=int(5 * scale))
    draw.line((top, seat), fill=stroke, width=int(5 * scale))
    draw.line((top, handle), fill=stroke, width=int(5 * scale))
    draw.line((handle, (x + 145 * scale, y - 98 * scale)), fill=stroke, width=int(4 * scale))
    draw.line((seat, (x + 45 * scale, y - 95 * scale)), fill=stroke, width=int(4 * scale))
    draw.line(((x + 80 * scale, y - 58 * scale), (x + 95 * scale, y - 108 * scale)), fill=stroke, width=int(5 * scale))
    draw.ellipse(
        (x + 88 * scale, y - 152 * scale, x + 112 * scale, y - 128 * scale),
        fill=stroke,
    )
    draw.line(((x + 100 * scale, y - 126 * scale), (x + 64 * scale, y - 98 * scale)), fill=stroke, width=int(5 * scale))
    draw.line(((x + 100 * scale, y - 118 * scale), (x + 135 * scale, y - 96 * scale)), fill=stroke, width=int(5 * scale))
    draw.line(((x + 70 * scale, y - 78 * scale), (x + 44 * scale, y - 28 * scale)), fill=stroke, width=int(5 * scale))
    draw.line(((x + 132 * scale, y - 88 * scale), (x + 150 * scale, y - 30 * scale)), fill=stroke, width=int(5 * scale))


def add_cyclist(base: Image.Image, x: float, y: float, scale: float = 1.0) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw_bicycle(draw, x, y, scale, (130, 235, 210, 190))
    draw.arc((x - 18, y - 195, x + 55, y - 120), start=195, end=335, fill=(55, 175, 255, 210), width=4)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


def add_nodes(base: Image.Image, nodes: Iterable[tuple[int, int]], color: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    points = list(nodes)
    for idx in range(len(points) - 1):
        draw.line((points[idx], points[idx + 1]), fill=color + (100,), width=3)
    for x, y in points:
        draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=color + (230,))
        draw.ellipse((x - 18, y - 18, x + 18, y + 18), outline=color + (70,), width=2)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


def add_phone(base: Image.Image, box: tuple[int, int, int, int]) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=42, outline=(101, 164, 255, 210), width=5, fill=(10, 18, 32, 160))
    draw.rounded_rectangle((x1 + 22, y1 + 28, x2 - 22, y2 - 30), radius=28, fill=(14, 26, 44, 185))
    draw.ellipse((x1 + 124, y2 - 20, x1 + 164, y2 + 20), outline=(105, 225, 180, 210), width=4)
    draw.line((x1 + 62, y1 + 120, x1 + 200, y1 + 210), fill=(92, 185, 255, 210), width=4)
    draw.line((x1 + 200, y1 + 210, x2 - 72, y1 + 140), fill=(92, 185, 255, 210), width=4)
    draw.line((x2 - 72, y1 + 140, x2 - 92, y2 - 130), fill=(92, 185, 255, 210), width=4)
    for px, py in [
        (x1 + 70, y1 + 128),
        (x1 + 200, y1 + 210),
        (x2 - 74, y1 + 142),
        (x2 - 92, y2 - 132),
    ]:
        draw.ellipse((px - 8, py - 8, px + 8, py + 8), fill=(95, 239, 199, 220))
    for i in range(4):
        top = y1 + 274 + i * 52
        draw.rounded_rectangle((x1 + 55, top, x2 - 55, top + 36), radius=18, fill=(22, 40, 67, 180))
    base.alpha_composite(layer)


def add_dashboard_panels(base: Image.Image, boxes: Iterable[tuple[int, int, int, int]]) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for idx, (x1, y1, x2, y2) in enumerate(boxes):
        tint = (14, 23, 40, 165 if idx % 2 == 0 else 150)
        stroke = (102, 168, 255, 180 if idx % 2 == 0 else 135)
        draw.rounded_rectangle((x1, y1, x2, y2), radius=26, fill=tint, outline=stroke, width=3)
        if idx % 3 == 0:
            draw.line((x1 + 18, y2 - 22, x1 + 76, y1 + 40, x1 + 150, y2 - 55, x2 - 28, y1 + 50), fill=(95, 239, 199, 180), width=4)
        elif idx % 3 == 1:
            for bar, h in enumerate([30, 52, 70, 42]):
                bx = x1 + 28 + bar * 44
                draw.rounded_rectangle((bx, y2 - h - 18, bx + 24, y2 - 18), radius=8, fill=(79, 157, 255, 190))
        else:
            draw.arc((x1 + 22, y1 + 18, x1 + 128, y1 + 124), start=180, end=340, fill=(95, 239, 199, 200), width=5)
            draw.arc((x1 + 40, y1 + 36, x1 + 110, y1 + 106), start=180, end=310, fill=(79, 157, 255, 220), width=5)
    base.alpha_composite(layer)


def add_weather_symbols(base: Image.Image) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse((1120, 115, 1265, 260), outline=(255, 213, 103, 200), width=6)
    for angle in range(0, 360, 45):
        cx, cy = 1192, 187
        x1 = cx + cos(angle * pi / 180) * 88
        y1 = cy + sin(angle * pi / 180) * 88
        x2 = cx + cos(angle * pi / 180) * 122
        y2 = cy + sin(angle * pi / 180) * 122
        draw.line((x1, y1, x2, y2), fill=(255, 213, 103, 180), width=4)
    cloud = [(820, 180), (870, 132), (928, 150), (984, 112), (1058, 150), (1098, 214), (1080, 262), (832, 262)]
    draw.rounded_rectangle((840, 180, 1080, 280), radius=44, fill=(35, 50, 79, 180), outline=(90, 168, 255, 180), width=3)
    draw.ellipse((830, 150, 915, 238), fill=(45, 63, 94, 200))
    draw.ellipse((896, 124, 992, 232), fill=(45, 63, 94, 200))
    draw.ellipse((966, 146, 1066, 246), fill=(45, 63, 94, 200))
    for x in (892, 948, 1010):
        draw.line((x, 278, x - 12, 338), fill=(95, 239, 199, 200), width=4)
        draw.line((x + 20, 278, x + 8, 338), fill=(95, 239, 199, 200), width=4)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


def add_pins(base: Image.Image, points: Iterable[tuple[int, int]]) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for x, y in points:
        draw.ellipse((x - 12, y - 30, x + 12, y - 6), fill=(95, 239, 199, 230))
        draw.polygon([(x, y + 14), (x - 12, y - 8), (x + 12, y - 8)], fill=(95, 239, 199, 200))
        draw.ellipse((x - 6, y - 24, x + 6, y - 12), fill=(10, 18, 30, 255))
    base.alpha_composite(layer)


def add_hazard(base: Image.Image) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.polygon(
        [(675, 665), (815, 665), (780, 720), (706, 720)],
        fill=(15, 22, 29, 255),
        outline=(239, 110, 99, 220),
    )
    draw.rounded_rectangle((950, 628, 1085, 658), radius=12, fill=(42, 60, 88, 210), outline=(95, 239, 199, 190), width=3)
    for idx in range(4):
        x = 950 + idx * 34
        draw.line((x, 656, x + 18, 618), fill=(95, 239, 199, 180), width=4)
    for radius in (85, 130, 178):
        draw.arc((618 - radius, 678 - radius, 618 + radius, 678 + radius), start=280, end=358, fill=(79, 157, 255, 120), width=4)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


def add_group_cyclists(base: Image.Image) -> None:
    positions = [(420, 705, 0.75), (590, 720, 0.84), (760, 700, 0.8), (925, 718, 0.9)]
    for x, y, scale in positions:
        add_cyclist(base, x, y, scale)


def add_topography(base: Image.Image) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for idx in range(5):
        margin = 70 + idx * 34
        draw.rounded_rectangle(
            (margin, margin, WIDTH - margin, HEIGHT - margin),
            radius=82 + idx * 4,
            outline=(55, 105, 165, 16),
            width=2,
        )
    base.alpha_composite(layer)


def build_cover(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), BG_TOP, (2, 8, 20))
    add_glow(img, (1260, 200), 240, BLUE, 115)
    add_glow(img, (320, 760), 260, GREEN, 90)
    add_diagonal_lines(img, opacity=26)
    add_road(img, center_shift=-60)
    add_nodes(
        img,
        [(1180, 160), (1280, 240), (1220, 362), (1335, 470), (1232, 604)],
        BLUE,
    )
    add_cyclist(img, 980, 630, 1.05)
    img.save(path)


def build_architecture(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (7, 11, 24), (5, 17, 31))
    add_glow(img, (280, 155), 220, BLUE, 90)
    add_glow(img, (1290, 760), 260, GREEN, 88)
    add_grid(img, step=92, opacity=18)
    add_phone(img, (96, 192, 330, 674))
    add_dashboard_panels(
        img,
        [
            (980, 150, 1455, 300),
            (1035, 340, 1480, 505),
            (940, 545, 1375, 760),
        ],
    )
    add_nodes(img, [(330, 404), (518, 312), (718, 404), (930, 292), (1120, 396)], GREEN)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for cx, cy, r in [(540, 312, 48), (718, 404, 72), (930, 292, 52), (1120, 396, 58)]:
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(101, 164, 255, 150), width=4, fill=(13, 21, 36, 110))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))
    img.save(path)


def build_mobile(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (8, 14, 28), (4, 8, 18))
    add_glow(img, (1210, 260), 235, BLUE, 110)
    add_glow(img, (270, 708), 220, GREEN, 95)
    add_grid(img, step=100, opacity=14)
    add_phone(img, (990, 110, 1298, 748))
    add_nodes(img, [(332, 220), (460, 294), (538, 446), (445, 602), (602, 710)], BLUE)
    add_pins(img, [(334, 222), (460, 294), (538, 446), (445, 602), (602, 710)])
    add_cyclist(img, 270, 700, 0.9)
    img.save(path)


def build_store(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (10, 12, 26), (5, 9, 17))
    add_glow(img, (1325, 210), 230, BLUE, 92)
    add_glow(img, (360, 690), 210, GREEN, 76)
    add_diagonal_lines(img, opacity=18)
    add_dashboard_panels(
        img,
        [
            (92, 160, 418, 350),
            (462, 154, 768, 364),
            (112, 406, 426, 712),
            (482, 416, 768, 710),
        ],
    )
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse((1025, 202, 1295, 472), outline=(95, 239, 199, 175), width=8)
    draw.ellipse((1192, 322, 1328, 458), outline=(79, 157, 255, 160), width=8)
    draw.rounded_rectangle((1008, 510, 1396, 715), radius=36, outline=(79, 157, 255, 150), fill=(13, 20, 34, 120), width=4)
    for idx in range(3):
        y = 556 + idx * 48
        draw.rounded_rectangle((1058, y, 1346, y + 26), radius=13, fill=(30, 46, 70, 170))
    img.alpha_composite(layer)
    img.save(path)


def build_coach(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (7, 14, 28), (3, 8, 18))
    add_glow(img, (1264, 188), 250, BLUE, 108)
    add_glow(img, (300, 742), 230, GREEN, 92)
    add_grid(img, step=84, opacity=16)
    add_dashboard_panels(img, [(905, 115, 1475, 735)])
    add_nodes(img, [(220, 652), (380, 544), (520, 600), (650, 466), (815, 530)], GREEN)
    add_pins(img, [(220, 652), (380, 544), (520, 600), (650, 466), (815, 530)])
    add_cyclist(img, 145, 738, 0.72)
    add_cyclist(img, 340, 648, 0.64)
    img.save(path)


def build_admin(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (8, 12, 25), (5, 9, 19))
    add_glow(img, (280, 205), 230, BLUE, 88)
    add_glow(img, (1345, 738), 230, GREEN, 72)
    add_grid(img, step=88, opacity=14)
    add_dashboard_panels(
        img,
        [
            (118, 120, 500, 290),
            (538, 120, 918, 290),
            (958, 120, 1450, 290),
            (118, 336, 660, 720),
            (704, 336, 1450, 720),
        ],
    )
    img.save(path)


def build_ai_weather(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (8, 12, 27), (3, 8, 18))
    add_glow(img, (1150, 165), 250, BLUE, 108)
    add_glow(img, (355, 745), 240, GREEN, 82)
    add_topography(img)
    add_nodes(img, [(170, 588), (330, 520), (515, 548), (690, 452), (870, 515)], MINT)
    add_weather_symbols(img)
    add_phone(img, (114, 160, 346, 636))
    img.save(path)


def build_road_safety(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (7, 11, 25), (4, 7, 15))
    add_glow(img, (1210, 185), 235, BLUE, 104)
    add_glow(img, (345, 770), 250, GREEN, 84)
    add_road(img, center_shift=-40)
    add_hazard(img)
    add_pins(img, [(523, 490), (962, 458), (1140, 555)])
    img.save(path)


def build_outcomes(path: Path) -> None:
    img = gradient_image((WIDTH, HEIGHT), (9, 14, 28), (6, 10, 18))
    add_glow(img, (1170, 120), 270, BLUE, 88)
    add_glow(img, (250, 168), 250, GREEN, 72)
    add_topography(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.ellipse((1020, 45, 1490, 470), fill=(64, 114, 196, 36))
    draw.ellipse((1120, 80, 1370, 330), fill=(64, 184, 157, 48))
    draw.rectangle((0, 655, WIDTH, HEIGHT), fill=(11, 18, 32, 180))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(18)))
    add_group_cyclists(img)
    add_nodes(img, [(170, 248), (332, 206), (488, 244), (648, 195), (820, 230)], BLUE)
    img.save(path)


BACKGROUND_BUILDERS = {
    "cover": build_cover,
    "architecture": build_architecture,
    "mobile": build_mobile,
    "store": build_store,
    "coach": build_coach,
    "admin": build_admin,
    "ai_weather": build_ai_weather,
    "road_safety": build_road_safety,
    "outcomes": build_outcomes,
}


def build_background_assets() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for name, builder in BACKGROUND_BUILDERS.items():
        builder(ASSETS_DIR / f"{name}.png")


def add_textbox(slide, left, top, width, height):
    box = slide.shapes.add_textbox(left, top, width, height)
    box.text_frame.word_wrap = True
    box.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    return box


def style_run(run, size: int, color: RGBColor = TEXT, bold: bool = False, name: str = "Aptos") -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold


def set_single_text(
    shape,
    text: str,
    size: int,
    color: RGBColor = TEXT,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    name: str = "Aptos",
) -> None:
    frame = shape.text_frame
    frame.clear()
    p = frame.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.05
    run = p.add_run()
    run.text = text
    style_run(run, size=size, color=color, bold=bold, name=name)


def add_paragraphs(shape, items: list[tuple[str, int]], font_size: int = 17) -> None:
    frame = shape.text_frame
    frame.clear()
    for index, (text, level) in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.level = level
        paragraph.space_after = Pt(5)
        paragraph.line_spacing = 1.1
        prefix = "• " if level == 0 else "◦ "
        run = paragraph.add_run()
        run.text = prefix + text
        style_run(run, size=max(font_size - level, 12), color=TEXT, bold=False)


def add_background(slide, image_name: str) -> None:
    slide.shapes.add_picture(str(ASSETS_DIR / f"{image_name}.png"), 0, 0, width=SLIDE_WIDTH, height=SLIDE_HEIGHT)
    overlay = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, SLIDE_WIDTH, SLIDE_HEIGHT)
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = DARK_RGB
    overlay.fill.transparency = 0.32
    overlay.line.fill.background()


def add_header(slide, section_label: str, title: str, slide_number: int) -> None:
    chip = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.45), Inches(1.6), Inches(0.42))
    chip.fill.solid()
    chip.fill.fore_color.rgb = BLUE_RGB
    chip.fill.transparency = 0.08
    chip.line.color.rgb = GREEN_RGB
    chip.line.transparency = 0.35
    set_single_text(chip, section_label, 11, color=TEXT, bold=True, align=PP_ALIGN.CENTER)

    title_box = add_textbox(slide, Inches(0.55), Inches(0.95), Inches(8.6), Inches(0.75))
    set_single_text(title_box, title, 24, bold=True)

    accent = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.55), Inches(1.65), Inches(2.7), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GREEN_RGB
    accent.line.fill.background()

    footer = add_textbox(slide, Inches(11.95), Inches(7.00), Inches(0.8), Inches(0.28))
    set_single_text(footer, f"{slide_number:02d}", 11, color=TEXT_MUTED, align=PP_ALIGN.RIGHT)


def add_panel(slide, left, top, width, height, alpha: float = 0.16):
    panel = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL_FILL
    panel.fill.transparency = alpha
    panel.line.color.rgb = PANEL_BORDER
    panel.line.transparency = 0.55
    return panel


def add_panel_title(slide, left, top, width, text: str, accent_color: RGBColor = GREEN_RGB) -> None:
    marker = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, Inches(0.32), Inches(0.32))
    marker.fill.solid()
    marker.fill.fore_color.rgb = accent_color
    marker.fill.transparency = 0.08
    marker.line.fill.background()
    label = add_textbox(slide, left + Inches(0.42), top - Inches(0.03), width - Inches(0.42), Inches(0.34))
    set_single_text(label, text, 16, bold=True)


def add_note_box(slide, left, top, width, text: str) -> None:
    box = add_panel(slide, left, top, width, Inches(0.65), alpha=0.10)
    box.line.color.rgb = GREEN_RGB
    note = add_textbox(slide, left + Inches(0.16), top + Inches(0.11), width - Inches(0.32), Inches(0.4))
    set_single_text(note, text, 12, color=TEXT_MUTED)


def add_connector_line(slide, x1, y1, x2, y2, color: RGBColor = BLUE_RGB) -> None:
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    conn.line.color.rgb = color
    conn.line.transparency = 0.25
    conn.line.width = Pt(2.2)


def add_architecture_diagram(slide) -> None:
    y = Inches(5.55)
    centers = [
        (Inches(1.25), "Mobile\nApp", BLUE_RGB),
        (Inches(3.05), "Laravel\nBackend", GREEN_RGB),
        (Inches(4.9), "Filament\nAdmin", BLUE_RGB),
        (Inches(6.75), "n8n", GREEN_RGB),
        (Inches(8.35), "AI", BLUE_RGB),
        (Inches(9.75), "Weather", GREEN_RGB),
        (Inches(11.2), "FCM", BLUE_RGB),
    ]
    prev = None
    for x, label, tone in centers:
        node = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.OVAL, x, y, Inches(1.08), Inches(1.08))
        node.fill.solid()
        node.fill.fore_color.rgb = tone
        node.fill.transparency = 0.22
        node.line.color.rgb = tone
        node.line.transparency = 0.18
        text = add_textbox(slide, x + Inches(0.08), y + Inches(0.27), Inches(0.92), Inches(0.44))
        set_single_text(text, label, 12, bold=True, align=PP_ALIGN.CENTER)
        if prev is not None:
            add_connector_line(slide, prev, y + Inches(0.54), x, y + Inches(0.54), color=TEXT_MUTED)
        prev = x


def add_workflow_diagram(slide, left: float, top: float, labels: list[str]) -> None:
    x = left
    centers = []
    for idx, label in enumerate(labels):
        width = Inches(1.45 if len(label) < 12 else 1.75)
        shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, x, top, width, Inches(0.55))
        shape.fill.solid()
        shape.fill.fore_color.rgb = BLUE_RGB if idx % 2 == 0 else GREEN_RGB
        shape.fill.transparency = 0.20
        shape.line.color.rgb = BLUE_RGB if idx % 2 == 0 else GREEN_RGB
        shape.line.transparency = 0.25
        txt = add_textbox(slide, x + Inches(0.06), top + Inches(0.08), width - Inches(0.12), Inches(0.34))
        set_single_text(txt, label, 11, bold=True, align=PP_ALIGN.CENTER)
        centers.append((x + width, width))
        x += width + Inches(0.28)
    cursor = left
    for idx, label in enumerate(labels[:-1]):
        w = Inches(1.45 if len(label) < 12 else 1.75)
        next_w = Inches(1.45 if len(labels[idx + 1]) < 12 else 1.75)
        start_x = cursor + w
        end_x = cursor + w + Inches(0.28)
        add_connector_line(slide, start_x, top + Inches(0.275), end_x, top + Inches(0.275), color=TEXT_MUTED)
        cursor += w + Inches(0.28)


def cover_slide(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "cover")
    overlay = add_panel(slide, Inches(0.50), Inches(0.50), Inches(6.4), Inches(5.9), alpha=0.10)
    overlay.line.color.rgb = BLUE_RGB
    title = add_textbox(slide, Inches(0.78), Inches(0.95), Inches(6.0), Inches(1.2))
    set_single_text(title, "Ride-ON-X Project", 28, bold=True)
    subtitle = add_textbox(slide, Inches(0.80), Inches(1.95), Inches(5.8), Inches(0.65))
    set_single_text(subtitle, "Complete System Description", 18, color=TEXT_MUTED)

    accent = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.80), Inches(2.62), Inches(2.15), Inches(0.07))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GREEN_RGB
    accent.line.fill.background()

    description = (
        "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, "
        "Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered services."
    )
    desc_box = add_textbox(slide, Inches(0.80), Inches(2.95), Inches(5.55), Inches(1.55))
    set_single_text(desc_box, description, 16, color=TEXT, bold=False)

    chips = [
        ("Mobile application", Inches(0.80), Inches(4.90), BLUE_RGB),
        ("Laravel backend", Inches(2.86), Inches(4.90), GREEN_RGB),
        ("Filament admin panel", Inches(4.92), Inches(4.90), BLUE_RGB),
        ("n8n workflows", Inches(0.80), Inches(5.45), GREEN_RGB),
        ("AI-powered services", Inches(2.66), Inches(5.45), BLUE_RGB),
        ("Weather service", Inches(5.00), Inches(5.45), GREEN_RGB),
    ]
    for label, left, top, tone in chips:
        chip = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, Inches(1.92), Inches(0.42))
        chip.fill.solid()
        chip.fill.fore_color.rgb = tone
        chip.fill.transparency = 0.16
        chip.line.color.rgb = tone
        chip.line.transparency = 0.32
        txt = add_textbox(slide, left + Inches(0.06), top + Inches(0.08), Inches(1.80), Inches(0.24))
        set_single_text(txt, label, 10, bold=True, align=PP_ALIGN.CENTER)

    footer = add_textbox(slide, Inches(10.8), Inches(6.92), Inches(2.0), Inches(0.28))
    set_single_text(footer, f"{index:02d}", 11, color=TEXT_MUTED, align=PP_ALIGN.RIGHT)


def slide_overview(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "cover")
    add_header(slide, "OVERVIEW", "Overview", index)
    panel = add_panel(slide, Inches(0.55), Inches(2.02), Inches(7.05), Inches(3.30), alpha=0.10)
    panel.line.color.rgb = GREEN_RGB
    paragraph = (
        "Ride-ON-X is a comprehensive cycling platform consisting of a mobile application, "
        "Laravel backend, Filament admin panel, n8n automation workflows, and AI-powered "
        "services. The platform is designed to enhance the cycling experience by managing "
        "rides and events, tracking rider performance, improving safety, providing an "
        "integrated e-commerce store, and delivering intelligent pre-ride notifications."
    )
    body = add_textbox(slide, Inches(0.82), Inches(2.35), Inches(6.55), Inches(2.55))
    set_single_text(body, paragraph, 18)

    highlight = add_panel(slide, Inches(8.12), Inches(2.14), Inches(4.60), Inches(2.95), alpha=0.12)
    highlight.line.color.rgb = BLUE_RGB
    add_panel_title(slide, Inches(8.36), Inches(2.34), Inches(4.0), "Platform Focus Areas", BLUE_RGB)
    lines = add_textbox(slide, Inches(8.34), Inches(2.88), Inches(4.05), Inches(1.9))
    add_paragraphs(
        lines,
        [
            ("managing rides and events", 0),
            ("tracking rider performance", 0),
            ("improving safety", 0),
            ("providing an integrated e-commerce store", 0),
            ("delivering intelligent pre-ride notifications", 0),
        ],
        font_size=16,
    )


def slide_system_1(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "architecture")
    add_header(slide, "1. SYSTEM ARCHITECTURE", "Mobile Application + Laravel Backend", index)
    add_panel(slide, Inches(0.55), Inches(2.05), Inches(5.85), Inches(3.20), alpha=0.12)
    add_panel(slide, Inches(6.72), Inches(2.05), Inches(5.95), Inches(3.20), alpha=0.12)

    add_panel_title(slide, Inches(0.78), Inches(2.24), Inches(5.3), "Mobile Application (Rider & Coach)", BLUE_RGB)
    body_left = add_textbox(slide, Inches(0.82), Inches(2.78), Inches(5.15), Inches(2.0))
    set_single_text(
        body_left,
        "The mobile application allows users to browse and join rides, manage ride requests, receive notifications, monitor performance, and access the integrated online store.",
        16,
    )

    add_panel_title(slide, Inches(6.96), Inches(2.24), Inches(5.4), "Laravel Backend (API & Business Logic)", GREEN_RGB)
    right_box = add_textbox(slide, Inches(6.98), Inches(2.78), Inches(5.10), Inches(2.20))
    add_paragraphs(
        right_box,
        [
            ("User authentication and authorization", 0),
            ("Ride and user management", 0),
            ("Join/cancel ride business rules", 0),
            ("Shopping cart, wishlist, and order management", 0),
            ("Notification storage", 0),
            ("Sending push notifications through Firebase Cloud Messaging (FCM)", 0),
        ],
        font_size=15,
    )
    add_architecture_diagram(slide)


def slide_system_2(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "admin")
    add_header(slide, "1. SYSTEM ARCHITECTURE", "Filament Admin Panel + Automation Workflows", index)
    add_panel(slide, Inches(0.55), Inches(2.03), Inches(5.90), Inches(3.35), alpha=0.12)
    add_panel(slide, Inches(6.76), Inches(2.03), Inches(5.90), Inches(3.35), alpha=0.12)

    add_panel_title(slide, Inches(0.78), Inches(2.24), Inches(5.2), "Filament Admin Panel", BLUE_RGB)
    left_intro = add_textbox(slide, Inches(0.82), Inches(2.78), Inches(5.05), Inches(0.58))
    set_single_text(left_intro, "The administration dashboard enables administrators to manage the entire platform, including:", 14, color=TEXT_MUTED)
    left_body = add_textbox(slide, Inches(0.82), Inches(3.30), Inches(5.10), Inches(1.82))
    add_paragraphs(
        left_body,
        [
            ("Products, categories, and brands", 0),
            ("Coupons and promotions", 0),
            ("Orders, payments, and delivery status", 0),
            ("Product reviews", 0),
            ("Group ride requests", 0),
            ("Other platform content and resources", 0),
        ],
        font_size=15,
    )

    add_panel_title(slide, Inches(6.98), Inches(2.24), Inches(5.2), "Automation Workflows (n8n)", GREEN_RGB)
    right_intro = add_textbox(slide, Inches(7.00), Inches(2.78), Inches(5.06), Inches(0.55))
    set_single_text(right_intro, "Automated workflows execute scheduled tasks before upcoming rides by:", 14, color=TEXT_MUTED)
    right_body = add_textbox(slide, Inches(7.00), Inches(3.28), Inches(5.06), Inches(1.90))
    add_paragraphs(
        right_body,
        [
            ("Retrieving ride participants", 0),
            ("Calling AI services", 0),
            ("Sending generated results to the backend for storage", 0),
            ("Triggering notifications to users", 0),
        ],
        font_size=15,
    )
    add_workflow_diagram(slide, Inches(1.05), Inches(5.72), ["Rides", "Participants", "n8n", "AI Services", "Backend", "Notifications"])


def slide_system_3(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "ai_weather")
    add_header(slide, "1. SYSTEM ARCHITECTURE", "AI Layer + Weather Service + FCM", index)
    add_panel(slide, Inches(0.55), Inches(2.00), Inches(6.20), Inches(3.65), alpha=0.10)
    add_panel(slide, Inches(7.02), Inches(2.00), Inches(5.63), Inches(1.60), alpha=0.10)
    add_panel(slide, Inches(7.02), Inches(3.82), Inches(5.63), Inches(1.83), alpha=0.10)

    add_panel_title(slide, Inches(0.80), Inches(2.22), Inches(5.4), "AI Layer (Gemini / Large Language Models)", BLUE_RGB)
    ai_intro = add_textbox(slide, Inches(0.82), Inches(2.78), Inches(5.48), Inches(0.55))
    set_single_text(ai_intro, "AI generates personalized Arabic recommendations before each ride, including:", 14, color=TEXT_MUTED)
    ai_body = add_textbox(slide, Inches(0.82), Inches(3.28), Inches(5.35), Inches(1.52))
    add_paragraphs(ai_body, [("Health advice", 0), ("Weather-based clothing recommendations", 0), ("Safety guidance", 0)], font_size=16)
    add_note_box(slide, Inches(0.82), Inches(4.98), Inches(5.55), "The generated recommendations are based on rider information, ride details, and environmental conditions.")

    add_panel_title(slide, Inches(7.24), Inches(2.24), Inches(5.1), "Weather Service (e.g., Open-Meteo)", GREEN_RGB)
    weather = add_textbox(slide, Inches(7.24), Inches(2.76), Inches(5.05), Inches(0.58))
    set_single_text(weather, "The weather service retrieves forecasts using the ride's starting coordinates and scheduled time, enabling personalized clothing and safety recommendations.", 14)

    add_panel_title(slide, Inches(7.24), Inches(4.04), Inches(5.1), "Firebase Cloud Messaging (FCM)", BLUE_RGB)
    fcm = add_textbox(slide, Inches(7.24), Inches(4.54), Inches(5.05), Inches(0.62))
    set_single_text(fcm, "FCM delivers push notifications to registered devices while keeping the complete notification history available inside the application (In-App Notifications).", 14)


def slide_rider_1(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "mobile")
    add_header(slide, "2. RIDER FEATURES", "Ride Management + User Profile", index)
    add_panel(slide, Inches(0.55), Inches(2.04), Inches(6.15), Inches(3.42), alpha=0.12)
    add_panel(slide, Inches(6.95), Inches(2.04), Inches(5.70), Inches(3.42), alpha=0.12)

    add_panel_title(slide, Inches(0.80), Inches(2.25), Inches(5.4), "Ride Management", BLUE_RGB)
    ride_box = add_textbox(slide, Inches(0.82), Inches(2.80), Inches(5.15), Inches(2.24))
    add_paragraphs(
        ride_box,
        [
            ("Browse available rides", 0),
            ("View ride details", 0),
            ("Join rides", 0),
            ("Cancel participation within the allowed timeframe", 0),
            ("View ride history and results", 0),
            ("Receive ride-related notifications", 0),
        ],
        font_size=16,
    )

    add_panel_title(slide, Inches(7.18), Inches(2.25), Inches(5.0), "User Profile", GREEN_RGB)
    profile_intro = add_textbox(slide, Inches(7.20), Inches(2.82), Inches(5.0), Inches(0.52))
    set_single_text(profile_intro, "Users can:", 14, color=TEXT_MUTED)
    profile_body = add_textbox(slide, Inches(7.20), Inches(3.25), Inches(4.90), Inches(1.50))
    add_paragraphs(
        profile_body,
        [
            ("View and update account information", 0),
            ("Manage health and fitness information (when applicable)", 0),
        ],
        font_size=16,
    )


def slide_rider_2(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "mobile")
    add_header(slide, "2. RIDER FEATURES", "Group Ride Requests + Notifications", index)
    add_panel(slide, Inches(0.55), Inches(2.02), Inches(6.12), Inches(3.45), alpha=0.12)
    add_panel(slide, Inches(6.92), Inches(2.02), Inches(5.73), Inches(3.45), alpha=0.12)

    add_panel_title(slide, Inches(0.80), Inches(2.24), Inches(5.4), "Group Ride Requests", BLUE_RGB)
    intro = add_textbox(slide, Inches(0.82), Inches(2.80), Inches(5.15), Inches(0.48))
    set_single_text(intro, "Users can:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(3.20), Inches(5.05), Inches(1.80))
    add_paragraphs(
        left,
        [
            ("Create private/group ride requests", 0),
            ("Track request status (Pending, Approved, Rejected)", 0),
            ("Edit requests while they remain pending", 0),
        ],
        font_size=16,
    )

    add_panel_title(slide, Inches(7.18), Inches(2.24), Inches(5.0), "Notifications", GREEN_RGB)
    right = add_textbox(slide, Inches(7.18), Inches(2.84), Inches(5.0), Inches(1.90))
    add_paragraphs(
        right,
        [
            ("Receive push notifications", 0),
            ("View notification list", 0),
            ("Read notification details inside the application", 0),
        ],
        font_size=16,
    )


def slide_rider_3(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "store")
    add_header(slide, "2. RIDER FEATURES", "E-Commerce Store", index)
    add_panel(slide, Inches(0.55), Inches(2.00), Inches(12.10), Inches(3.95), alpha=0.10)
    intro = add_textbox(slide, Inches(0.82), Inches(2.25), Inches(3.2), Inches(0.45))
    set_single_text(intro, "The store includes:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(2.72), Inches(5.45), Inches(2.85))
    add_paragraphs(
        left,
        [
            ("Product catalog browsing", 0),
            ("Categories and brands", 0),
            ("Product details", 0),
            ("Customer reviews", 0),
            ("Shopping cart management", 0),
            ("Quantity updates", 0),
            ("Stock validation", 0),
        ],
        font_size=16,
    )
    right = add_textbox(slide, Inches(6.65), Inches(2.72), Inches(5.45), Inches(2.85))
    add_paragraphs(
        right,
        [
            ("Wishlist management", 0),
            ("Coupon application during checkout", 0),
            ("Order creation", 0),
            ("Order tracking", 0),
            ("Order cancellation (according to business rules)", 0),
            ("Product review submission", 0),
        ],
        font_size=16,
    )
    add_workflow_diagram(slide, Inches(2.10), Inches(6.20), ["Catalog", "Cart", "Coupon", "Checkout", "Tracking", "Reviews"])


def slide_coach(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "coach")
    add_header(slide, "3. COACH FEATURES", "Coach Features (If Enabled)", index)
    add_panel(slide, Inches(0.55), Inches(2.02), Inches(5.90), Inches(3.55), alpha=0.12)
    intro = add_textbox(slide, Inches(0.82), Inches(2.32), Inches(3.5), Inches(0.48))
    set_single_text(intro, "Coaches can:", 15, color=TEXT_MUTED)
    body = add_textbox(slide, Inches(0.82), Inches(2.80), Inches(5.10), Inches(2.35))
    add_paragraphs(
        body,
        [
            ("Sign in securely", 0),
            ("View assigned rides", 0),
            ("Monitor rider GPS locations", 0),
            ("Track attendance", 0),
            ("Handle ride exceptions", 0),
            ("Receive ride notifications", 0),
        ],
        font_size=17,
    )
    callout = add_panel(slide, Inches(7.05), Inches(2.20), Inches(5.10), Inches(2.00), alpha=0.12)
    callout.line.color.rgb = GREEN_RGB
    callout_title = add_textbox(slide, Inches(7.35), Inches(2.52), Inches(4.5), Inches(0.36))
    set_single_text(callout_title, "Assigned rides + GPS locations", 18, bold=True)
    add_workflow_diagram(slide, Inches(7.28), Inches(3.10), ["Assigned rides", "GPS locations", "Attendance", "Exceptions", "Notifications"])


def slide_admin_1(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "admin")
    add_header(slide, "4. ADMINISTRATION FEATURES", "Store Management + Coupon Management", index)
    add_panel(slide, Inches(0.55), Inches(2.02), Inches(6.10), Inches(3.50), alpha=0.12)
    add_panel(slide, Inches(6.92), Inches(2.02), Inches(5.73), Inches(3.50), alpha=0.12)
    intro = add_textbox(slide, Inches(0.82), Inches(2.22), Inches(4.2), Inches(0.42))
    set_single_text(intro, "Administrators can manage:", 14, color=TEXT_MUTED)
    add_panel_title(slide, Inches(0.80), Inches(2.62), Inches(5.2), "Store Management", BLUE_RGB)
    left = add_textbox(slide, Inches(0.82), Inches(3.18), Inches(5.20), Inches(2.0))
    add_paragraphs(
        left,
        [
            ("Products", 0),
            ("Categories", 0),
            ("Brands", 0),
            ("Product activation/deactivation", 0),
            ("Product editing", 0),
            ("Product deletion", 0),
        ],
        font_size=16,
    )

    add_panel_title(slide, Inches(7.18), Inches(2.22), Inches(5.0), "Coupon Management", GREEN_RGB)
    coupon_intro = add_textbox(slide, Inches(7.20), Inches(2.78), Inches(5.0), Inches(0.42))
    set_single_text(coupon_intro, "Support includes:", 14, color=TEXT_MUTED)
    right = add_textbox(slide, Inches(7.20), Inches(3.15), Inches(4.9), Inches(1.85))
    add_paragraphs(
        right,
        [
            ("Percentage discounts", 0),
            ("Fixed amount discounts", 0),
            ("Validity periods", 0),
            ("Usage limits", 0),
        ],
        font_size=16,
    )


def slide_admin_2(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "admin")
    add_header(slide, "4. ADMINISTRATION FEATURES", "Order Management + Product Reviews", index)
    add_panel(slide, Inches(0.55), Inches(2.04), Inches(6.16), Inches(3.42), alpha=0.12)
    add_panel(slide, Inches(6.95), Inches(2.04), Inches(5.70), Inches(3.42), alpha=0.12)

    add_panel_title(slide, Inches(0.80), Inches(2.26), Inches(5.2), "Order Management", BLUE_RGB)
    order_intro = add_textbox(slide, Inches(0.82), Inches(2.82), Inches(5.0), Inches(0.42))
    set_single_text(order_intro, "Administrators can update:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(3.18), Inches(5.10), Inches(1.92))
    add_paragraphs(
        left,
        [
            ("Order status", 0),
            ("Payment status", 0),
            ("Delivery status", 0),
            ("Delivery dates", 0),
            ("Internal administrative notes", 0),
        ],
        font_size=16,
    )
    add_note_box(slide, Inches(0.82), Inches(5.10), Inches(5.40), "Order items and totals remain read-only.")

    add_panel_title(slide, Inches(7.18), Inches(2.26), Inches(5.0), "Product Reviews", GREEN_RGB)
    right_intro = add_textbox(slide, Inches(7.20), Inches(2.82), Inches(5.0), Inches(0.42))
    set_single_text(right_intro, "Administrators can:", 14, color=TEXT_MUTED)
    right = add_textbox(slide, Inches(7.20), Inches(3.18), Inches(4.90), Inches(1.55))
    add_paragraphs(
        right,
        [
            ("Approve reviews", 0),
            ("Hide reviews", 0),
            ("Delete reviews", 0),
        ],
        font_size=16,
    )


def slide_admin_3(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "admin")
    add_header(slide, "4. ADMINISTRATION FEATURES", "Group Ride Requests + Platform Content Management", index)
    add_panel(slide, Inches(0.55), Inches(2.00), Inches(6.20), Inches(3.58), alpha=0.12)
    add_panel(slide, Inches(7.00), Inches(2.00), Inches(5.65), Inches(3.58), alpha=0.12)

    add_panel_title(slide, Inches(0.80), Inches(2.22), Inches(5.4), "Group Ride Requests", BLUE_RGB)
    left_intro = add_textbox(slide, Inches(0.82), Inches(2.80), Inches(5.0), Inches(0.42))
    set_single_text(left_intro, "Administrators can:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(3.16), Inches(5.12), Inches(1.95))
    add_paragraphs(
        left,
        [
            ("View submitted requests", 0),
            ("Review request details", 0),
            ("Approve or reject requests", 0),
            ("Add administrative notes", 0),
            ("Prevent duplicate processing of completed requests", 0),
        ],
        font_size=16,
    )

    add_panel_title(slide, Inches(7.22), Inches(2.22), Inches(5.0), "Platform Content Management", GREEN_RGB)
    right_intro = add_textbox(slide, Inches(7.24), Inches(2.80), Inches(5.0), Inches(0.42))
    set_single_text(right_intro, "Additional resources managed through Filament include:", 14, color=TEXT_MUTED)
    right = add_textbox(slide, Inches(7.24), Inches(3.20), Inches(4.95), Inches(1.98))
    add_paragraphs(
        right,
        [
            ("Rides", 0),
            ("Participants", 0),
            ("Events", 0),
            ("Coaches", 0),
            ("Memories", 0),
            ("Fitness records", 0),
            ("Other platform resources", 0),
        ],
        font_size=15,
    )


def slide_ai_1(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "ai_weather")
    add_header(slide, "5. AUTOMATION & ARTIFICIAL INTELLIGENCE", "Automation Overview + Health Tip Workflow", index)
    add_panel(slide, Inches(0.55), Inches(2.00), Inches(3.60), Inches(3.70), alpha=0.12)
    add_panel(slide, Inches(4.42), Inches(2.00), Inches(8.23), Inches(3.70), alpha=0.12)

    overview = add_textbox(slide, Inches(0.82), Inches(2.34), Inches(3.05), Inches(0.72))
    set_single_text(overview, "Before each scheduled ride, n8n automatically executes predefined workflows.", 15)
    add_workflow_diagram(slide, Inches(0.86), Inches(3.42), ["Ride", "n8n", "AI", "Backend", "FCM"])

    add_panel_title(slide, Inches(4.68), Inches(2.22), Inches(7.5), "Health Tip Workflow", GREEN_RGB)
    intro = add_textbox(slide, Inches(4.70), Inches(2.76), Inches(3.8), Inches(0.42))
    set_single_text(intro, "The workflow:", 14, color=TEXT_MUTED)
    body_left = add_textbox(slide, Inches(4.70), Inches(3.12), Inches(3.78), Inches(2.10))
    add_paragraphs(
        body_left,
        [
            ("Retrieves participants of upcoming rides", 0),
            ("Reads ride information", 0),
            ("Retrieves rider fitness profiles (if available)", 0),
            ("Generates personalized health advice in Arabic using AI", 0),
        ],
        font_size=15,
    )
    body_right = add_textbox(slide, Inches(8.58), Inches(3.12), Inches(3.55), Inches(2.10))
    add_paragraphs(
        body_right,
        [
            ("Sends the generated recommendation to the backend", 0),
            ("Stores it as a pre_ride_health_tip notification", 0),
            ("Sends push notifications through FCM (if enabled)", 0),
            ("Prevents duplicate notifications within a configured time window", 0),
        ],
        font_size=15,
    )


def slide_ai_2(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "ai_weather")
    add_header(slide, "5. AUTOMATION & ARTIFICIAL INTELLIGENCE", "Weather & Clothing Workflow", index)
    add_panel(slide, Inches(0.55), Inches(2.02), Inches(12.10), Inches(3.95), alpha=0.10)
    intro = add_textbox(slide, Inches(0.82), Inches(2.26), Inches(2.8), Inches(0.42))
    set_single_text(intro, "The workflow:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(2.68), Inches(5.45), Inches(2.70))
    add_paragraphs(
        left,
        [
            ("Retrieves ride information and participants", 0),
            ("Obtains ride coordinates and start time", 0),
            ("Requests weather forecasts", 0),
            ("Generates an AI summary including:", 0),
            ("Weather conditions", 1),
            ("Recommended clothing", 1),
            ("Safety precautions", 1),
        ],
        font_size=16,
    )
    right = add_textbox(slide, Inches(6.62), Inches(2.68), Inches(5.45), Inches(2.70))
    add_paragraphs(
        right,
        [
            ("Sends the generated advice to the backend", 0),
            ("Stores it as a pre_ride_weather notification", 0),
            ("Optionally sends a push notification through FCM", 0),
        ],
        font_size=16,
    )
    add_note_box(
        slide,
        Inches(0.80),
        Inches(5.58),
        Inches(11.35),
        "Even when push notifications are disabled, all generated notifications remain accessible inside the application.",
    )


def slide_safety_1(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "road_safety")
    add_header(slide, "6. ROAD SAFETY & ROAD CONDITION ANALYSIS", "Road Tracking Mode", index)
    intro_box = add_panel(slide, Inches(0.55), Inches(1.98), Inches(12.10), Inches(0.90), alpha=0.10)
    intro_box.line.color.rgb = GREEN_RGB
    intro = add_textbox(slide, Inches(0.84), Inches(2.26), Inches(11.4), Inches(0.38))
    set_single_text(intro, "The platform supports intelligent road monitoring through smartphone sensors.", 15)

    add_panel(slide, Inches(0.55), Inches(3.08), Inches(5.80), Inches(2.65), alpha=0.12)
    add_panel(slide, Inches(6.72), Inches(3.08), Inches(5.93), Inches(2.65), alpha=0.12)
    add_panel_title(slide, Inches(0.80), Inches(3.28), Inches(5.0), "Road Tracking Mode", BLUE_RGB)
    left_intro = add_textbox(slide, Inches(0.82), Inches(3.84), Inches(4.6), Inches(0.42))
    set_single_text(left_intro, "The mobile application collects:", 14, color=TEXT_MUTED)
    left = add_textbox(slide, Inches(0.82), Inches(4.20), Inches(4.85), Inches(1.15))
    add_paragraphs(left, [("GPS location", 0), ("Accelerometer data", 0), ("Gyroscope data", 0)], font_size=17)

    right = add_textbox(slide, Inches(6.98), Inches(3.92), Inches(5.15), Inches(0.92))
    set_single_text(right, "The collected information is transmitted to the backend.", 16)
    add_workflow_diagram(slide, Inches(6.92), Inches(4.68), ["Sensors", "Mobile App", "Backend", "Storage"])


def slide_safety_2(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "road_safety")
    add_header(slide, "6. ROAD SAFETY & ROAD CONDITION ANALYSIS", "Deep Learning Road Classification", index)
    add_panel(slide, Inches(0.55), Inches(2.00), Inches(12.10), Inches(4.00), alpha=0.10)
    intro = add_textbox(slide, Inches(0.82), Inches(2.28), Inches(11.2), Inches(0.58))
    set_single_text(
        intro,
        "An LSTM deep learning model classifies road conditions into categories such as:",
        15,
        color=TEXT_MUTED,
    )
    left = add_textbox(slide, Inches(0.82), Inches(2.90), Inches(4.20), Inches(1.40))
    add_paragraphs(left, [("Normal road", 0), ("Pothole", 0), ("Speed bump", 0)], font_size=18)

    mid = add_textbox(slide, Inches(4.85), Inches(2.90), Inches(3.0), Inches(0.38))
    set_single_text(mid, "When an obstacle is detected:", 14, color=TEXT_MUTED)
    center = add_textbox(slide, Inches(4.85), Inches(3.24), Inches(3.35), Inches(1.80))
    add_paragraphs(
        center,
        [
            ("Its location is stored in the database.", 0),
            ("It may be displayed on the map.", 0),
            ("It can be used for future safety alerts.", 0),
        ],
        font_size=16,
    )

    right = add_textbox(slide, Inches(8.52), Inches(2.88), Inches(3.55), Inches(2.15))
    set_single_text(
        right,
        "If a rider approaches an obstacle within a configurable distance (e.g., 5 meters), the application can issue a warning notification.",
        16,
    )
    add_workflow_diagram(slide, Inches(1.24), Inches(5.66), ["Sensors", "LSTM Model", "Obstacle", "Map", "Warning"])


def slide_outcomes(prs: Presentation, index: int) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide, "outcomes")
    add_header(slide, "7. EXPECTED PROJECT OUTCOMES", "Expected Project Outcomes", index)
    add_panel(slide, Inches(0.55), Inches(2.02), Inches(6.15), Inches(3.70), alpha=0.10)
    add_panel(slide, Inches(6.92), Inches(2.02), Inches(5.73), Inches(3.70), alpha=0.10)

    left = add_textbox(slide, Inches(0.82), Inches(2.38), Inches(5.10), Inches(2.80))
    add_paragraphs(
        left,
        [
            ("A fully organized cycling experience with rides, events, groups, and performance tracking.", 0),
            ("A complete e-commerce experience from browsing products to placing orders and submitting reviews.", 0),
        ],
        font_size=18,
    )
    right = add_textbox(slide, Inches(7.18), Inches(2.38), Inches(4.90), Inches(2.80))
    add_paragraphs(
        right,
        [
            ("Intelligent pre-ride communication powered by AI, including health, weather, clothing, and safety recommendations.", 0),
            ("Reliable notifications through both in-app storage and Firebase Cloud Messaging.", 0),
            ("Efficient platform management through the Filament Admin Panel, including products, orders, reviews, coupons, group ride requests, and platform content management.", 0),
        ],
        font_size=16,
    )


def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    cover_slide(prs, 1)
    slide_overview(prs, 2)
    slide_system_1(prs, 3)
    slide_system_2(prs, 4)
    slide_system_3(prs, 5)
    slide_rider_1(prs, 6)
    slide_rider_2(prs, 7)
    slide_rider_3(prs, 8)
    slide_coach(prs, 9)
    slide_admin_1(prs, 10)
    slide_admin_2(prs, 11)
    slide_admin_3(prs, 12)
    slide_ai_1(prs, 13)
    slide_ai_2(prs, 14)
    slide_safety_1(prs, 15)
    slide_safety_2(prs, 16)
    slide_outcomes(prs, 17)

    prs.save(OUTPUT_FILE)


def main() -> None:
    build_background_assets()
    build_presentation()
    print(f"Created presentation at {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

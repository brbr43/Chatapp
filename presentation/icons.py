"""Generates clean, consistent line-style icons (transparent PNGs) for the
Ride-ON-X presentation. Monochrome light strokes so they read on dark panels."""
import math
import os
from PIL import Image, ImageDraw

S = 256
LIGHT = (233, 240, 245, 255)
CX = CY = S / 2


def _canvas():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _stroke(d, pts, w=17, fill=LIGHT):
    if len(pts) >= 2:
        d.line(pts, fill=fill, width=w, joint="curve")
    r = w / 2.0
    for (x, y) in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _circle(d, cx, cy, r, w=17, outline=LIGHT, fill=None):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=outline, width=w, fill=fill)


def _dot(d, cx, cy, r, fill=LIGHT):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def _rrect(d, box, radius, w=17, outline=LIGHT, fill=None):
    d.rounded_rectangle(box, radius=radius, outline=outline, width=w, fill=fill)


# ---- individual icons -------------------------------------------------------

def bike(d):
    _circle(d, 66, 176, 44, w=15)
    _circle(d, 190, 176, 44, w=15)
    _stroke(d, [(66, 176), (120, 176), (150, 96), (190, 176)], w=14)
    _stroke(d, [(120, 176), (150, 96)], w=14)
    _stroke(d, [(120, 96), (168, 96)], w=14)  # handlebar
    _stroke(d, [(112, 100), (128, 100)], w=13)  # seat
    _dot(d, 150, 96, 8)


def phone(d):
    _rrect(d, [88, 40, 168, 216], 26, w=15)
    _stroke(d, [(112, 62), (144, 62)], w=11)
    _dot(d, 128, 196, 8)


def server(d):
    for ty in (64, 118, 172):
        _rrect(d, [56, ty, 200, ty + 36], 10, w=13)
        _dot(d, 80, ty + 18, 6)
        _stroke(d, [(104, ty + 18), (176, ty + 18)], w=9)


def database(d):
    d.ellipse([64, 48, 192, 96], outline=LIGHT, width=15)
    _stroke(d, [(64, 72), (64, 184)], w=15)
    _stroke(d, [(192, 72), (192, 184)], w=15)
    d.arc([64, 160, 192, 208], 0, 180, fill=LIGHT, width=15)
    d.arc([64, 104, 192, 152], 0, 180, fill=LIGHT, width=12)


def sliders(d):
    for i, y in enumerate((80, 128, 176)):
        _stroke(d, [(56, y), (200, y)], w=13)
        kx = (96, 168, 128)[i]
        _dot(d, kx, y, 17)
        _dot(d, kx, y, 8, fill=(10, 14, 18, 255))


def workflow(d):
    _circle(d, 64, 80, 26, w=14)
    _circle(d, 192, 64, 24, w=14)
    _circle(d, 176, 190, 26, w=14)
    _stroke(d, [(88, 84), (168, 68)], w=12)
    _stroke(d, [(80, 102), (162, 172)], w=12)


def chip(d):
    _rrect(d, [72, 72, 184, 184], 16, w=15)
    _rrect(d, [104, 104, 152, 152], 8, w=13)
    for x in (100, 128, 156):
        _stroke(d, [(x, 44), (x, 72)], w=11)
        _stroke(d, [(x, 184), (x, 212)], w=11)
    for y in (100, 128, 156):
        _stroke(d, [(44, y), (72, y)], w=11)
        _stroke(d, [(184, y), (212, y)], w=11)


def cloud(d):
    d.arc([60, 108, 140, 188], 90, 270, fill=LIGHT, width=15)
    _circle(d, 128, 108, 40, w=15)
    _circle(d, 176, 130, 34, w=15)
    _stroke(d, [(78, 172), (196, 172)], w=15)


def weather(d):
    _circle(d, 104, 92, 30, w=13)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        _stroke(d, [(104 + 40 * math.cos(rad), 92 + 40 * math.sin(rad)),
                    (104 + 56 * math.cos(rad), 92 + 56 * math.sin(rad))], w=9)
    d.arc([96, 150, 168, 222], 90, 270, fill=LIGHT, width=14)
    _circle(d, 158, 150, 30, w=14)
    _stroke(d, [(112, 208), (196, 208)], w=14)


def bell(d):
    d.arc([76, 68, 180, 196], 180, 360, fill=LIGHT, width=15)
    _stroke(d, [(76, 132), (76, 176)], w=15)
    _stroke(d, [(180, 132), (180, 176)], w=15)
    _stroke(d, [(60, 176), (196, 176)], w=15)
    _stroke(d, [(128, 52), (128, 68)], w=13)
    d.arc([116, 186, 140, 210], 0, 180, fill=LIGHT, width=13)


def cart(d):
    _stroke(d, [(40, 60), (68, 60), (92, 168), (188, 168)], w=14)
    _stroke(d, [(80, 88), (204, 88), (188, 152), (92, 152)], w=14)
    _circle(d, 100, 196, 15, w=12)
    _circle(d, 180, 196, 15, w=12)


def route(d):
    d.arc([60, 60, 150, 150], 180, 360, fill=LIGHT, width=15)
    d.arc([106, 106, 196, 196], 0, 180, fill=LIGHT, width=15)
    _stroke(d, [(60, 105), (60, 150)], w=15)
    _stroke(d, [(196, 106), (196, 151)], w=15)
    _dot(d, 60, 60, 16)
    _circle(d, 196, 196, 18, w=13)


def user(d):
    _circle(d, 128, 96, 38, w=15)
    d.arc([56, 150, 200, 300], 180, 360, fill=LIGHT, width=15)


def users(d):
    _circle(d, 100, 100, 34, w=14)
    d.arc([40, 150, 160, 280], 180, 360, fill=LIGHT, width=14)
    _circle(d, 178, 112, 26, w=13)
    d.arc([146, 156, 232, 260], 200, 340, fill=LIGHT, width=13)


def key(d):
    _circle(d, 96, 100, 36, w=15)
    _stroke(d, [(120, 124), (204, 208)], w=15)
    _stroke(d, [(176, 180), (200, 156)], w=13)
    _stroke(d, [(196, 200), (216, 180)], w=13)


def mappin(d):
    d.pieslice([70, 44, 186, 160], 0, 360, outline=LIGHT, width=15)
    _stroke(d, [(84, 128), (128, 212), (172, 128)], w=15)
    _dot(d, 128, 102, 20)
    _dot(d, 128, 102, 9, fill=(10, 14, 18, 255))


def check(d):
    _circle(d, 128, 128, 78, w=15)
    _stroke(d, [(92, 130), (118, 158), (170, 100)], w=16)


def alert(d):
    _stroke(d, [(128, 52), (212, 200), (44, 200), (128, 52)], w=15)
    _stroke(d, [(128, 108), (128, 158)], w=15)
    _dot(d, 128, 182, 9)


def box(d):
    _stroke(d, [(128, 44), (208, 88), (208, 168), (128, 212), (48, 168), (48, 88), (128, 44)], w=14)
    _stroke(d, [(48, 88), (128, 132), (208, 88)], w=13)
    _stroke(d, [(128, 132), (128, 212)], w=13)


def tag(d):
    _stroke(d, [(44, 44), (140, 44), (216, 120), (120, 216), (44, 140), (44, 44)], w=14)
    _circle(d, 82, 82, 16, w=12)


def receipt(d):
    _stroke(d, [(70, 40), (70, 216), (92, 200), (114, 216), (136, 200),
                (158, 216), (180, 200), (186, 216), (186, 40), (70, 40)], w=13)
    for y in (86, 122, 158):
        _stroke(d, [(94, y), (162, y)], w=10)


def star(d):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 92 if i % 2 == 0 else 40
        pts.append((CX + r * math.cos(ang), CY + r * math.sin(ang)))
    pts.append(pts[0])
    _stroke(d, pts, w=14)


def layers(d):
    _stroke(d, [(128, 44), (216, 90), (128, 136), (40, 90), (128, 44)], w=13)
    _stroke(d, [(56, 128), (128, 166), (200, 128)], w=13)
    _stroke(d, [(56, 166), (128, 204), (200, 166)], w=13)


def heart(d):
    d.arc([56, 66, 128, 138], 150, 360, fill=LIGHT, width=16)
    d.arc([128, 66, 200, 138], 180, 30, fill=LIGHT, width=16)
    _stroke(d, [(64, 122), (128, 208), (192, 122)], w=16)


def pulse(d):
    _stroke(d, [(40, 128), (92, 128), (112, 80), (140, 184), (162, 128), (216, 128)], w=15)


def road(d):
    _stroke(d, [(88, 40), (48, 216)], w=15)
    _stroke(d, [(168, 40), (208, 216)], w=15)
    for y0 in (56, 108, 160):
        _stroke(d, [(128, y0), (128, y0 + 26)], w=13)


def waveform(d):
    pts = [(36, 128)]
    for i, x in enumerate(range(60, 224, 24)):
        amp = (58, 30, 74, 24, 50, 34, 60)[i % 7]
        pts.append((x, 128 - amp if i % 2 == 0 else 128 + amp))
    pts.append((224, 128))
    _stroke(d, pts, w=13)


def trophy(d):
    _stroke(d, [(84, 48), (172, 48), (168, 120), (88, 120), (84, 48)], w=14)
    d.arc([44, 48, 96, 116], 90, 270, fill=LIGHT, width=13)
    d.arc([160, 48, 212, 116], 270, 90, fill=LIGHT, width=13)
    _stroke(d, [(128, 120), (128, 168)], w=14)
    _stroke(d, [(96, 208), (160, 208)], w=15)
    _stroke(d, [(108, 168), (148, 168), (160, 208), (96, 208), (108, 168)], w=13)


def gear(d):
    teeth = 8
    ro, ri = 96, 74
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        a2 = a + math.pi / teeth * 0.6
        a1 = a - math.pi / teeth * 0.6
        poly = [
            (CX + ri * math.cos(a1), CY + ri * math.sin(a1)),
            (CX + ro * math.cos(a1), CY + ro * math.sin(a1)),
            (CX + ro * math.cos(a2), CY + ro * math.sin(a2)),
            (CX + ri * math.cos(a2), CY + ri * math.sin(a2)),
        ]
        d.polygon(poly, fill=LIGHT)
    _circle(d, CX, CY, 68, w=18)
    _circle(d, CX, CY, 30, w=16)


def calendar(d):
    _rrect(d, [48, 60, 208, 208], 16, w=14)
    _stroke(d, [(48, 100), (208, 100)], w=13)
    _stroke(d, [(92, 44), (92, 76)], w=13)
    _stroke(d, [(164, 44), (164, 76)], w=13)
    for gy in (134, 174):
        for gx in (86, 128, 170):
            _dot(d, gx, gy, 7)


def shield(d):
    _stroke(d, [(128, 40), (200, 72), (200, 128), (128, 216), (56, 128), (56, 72), (128, 40)], w=14)
    _stroke(d, [(96, 126), (120, 152), (166, 96)], w=15)


def gps(d):
    _circle(d, CX, CY, 30, w=15)
    _dot(d, CX, CY, 9)
    for a in range(0, 360, 90):
        rad = math.radians(a)
        _stroke(d, [(CX + 44 * math.cos(rad), CY + 44 * math.sin(rad)),
                    (CX + 78 * math.cos(rad), CY + 78 * math.sin(rad))], w=13)


def lightning(d):
    _stroke(d, [(150, 36), (86, 138), (128, 138), (104, 220), (176, 108), (132, 108), (150, 36)], w=13)


def flag(d):
    _stroke(d, [(72, 40), (72, 220)], w=15)
    _stroke(d, [(72, 56), (196, 56), (168, 96), (196, 136), (72, 136)], w=13)


ICONS = {
    "bike": bike, "phone": phone, "server": server, "database": database,
    "sliders": sliders, "workflow": workflow, "chip": chip, "cloud": cloud,
    "weather": weather, "bell": bell, "cart": cart, "route": route, "user": user,
    "users": users, "key": key, "mappin": mappin, "check": check, "alert": alert,
    "box": box, "tag": tag, "receipt": receipt, "star": star, "layers": layers,
    "heart": heart, "pulse": pulse, "road": road, "waveform": waveform,
    "trophy": trophy, "gear": gear, "calendar": calendar, "shield": shield,
    "gps": gps, "lightning": lightning, "flag": flag,
}


def generate(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name, fn in ICONS.items():
        img, d = _canvas()
        fn(d)
        img.save(os.path.join(out_dir, f"{name}.png"))
    return out_dir


if __name__ == "__main__":
    generate(os.path.join(os.path.dirname(__file__), "icons"))
    print("icons generated")

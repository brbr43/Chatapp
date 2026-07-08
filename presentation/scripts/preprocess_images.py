"""
Preprocessing step for Ride-ON-X presentation assets.

- Converts generated glow icons (which come back as flat RGB images with a
  baked-in checkerboard background) into clean RGBA icons with a real alpha
  channel, so they can be placed as glowing badges on top of any background.
- Prepares full-bleed 1920x1080 background variants with dark
  cycling/technology themed overlays (gradient for content slides, vignette
  for divider/title slides) so on-slide text stays readable.

Outputs are written to /tmp/ride_on_x_build (not committed to the repo -
only the final .pptx and the original source assets are committed).
"""

import os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS_SRC = os.path.join(ROOT, "assets", "icons")
BG_SRC = os.path.join(ROOT, "assets", "backgrounds")

BUILD_DIR = "/tmp/ride_on_x_build"
ICONS_OUT = os.path.join(BUILD_DIR, "icons")
BG_OUT = os.path.join(BUILD_DIR, "backgrounds")

os.makedirs(ICONS_OUT, exist_ok=True)
os.makedirs(BG_OUT, exist_ok=True)

SLIDE_W, SLIDE_H = 1920, 1080

# Dark navy tone used for overlays, matches the deck's base background color.
OVERLAY_RGB = (7, 11, 18)


def process_icon(path, out_path):
    """Turn a glow-icon-on-checkerboard PNG into a clean RGBA cutout."""
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(np.float32)

    # Luminance drives the alpha: bright glow pixels become opaque,
    # the dark/checkerboard backdrop becomes transparent.
    luminance = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])

    lo, hi = 26.0, 108.0
    alpha = np.clip((luminance - lo) / (hi - lo), 0.0, 1.0)
    alpha = alpha ** 0.85
    alpha_img = Image.fromarray((alpha * 255).astype(np.uint8), mode="L")
    alpha_img = alpha_img.filter(ImageFilter.GaussianBlur(0.6))

    rgba = im.convert("RGBA")
    rgba.putalpha(alpha_img)

    # Boost saturation/brightness slightly so the glow reads well when small.
    rgba_arr = np.asarray(rgba).astype(np.float32)
    rgba_arr[:, :, :3] = np.clip(rgba_arr[:, :, :3] * 1.15, 0, 255)
    out = Image.fromarray(rgba_arr.astype(np.uint8), mode="RGBA")

    # Trim to content bounding box with a small margin, keeps icon centered.
    bbox = out.getbbox()
    if bbox:
        l, t, r, b = bbox
        pad = int(max(r - l, b - t) * 0.08)
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(out.width, r + pad)
        b = min(out.height, b + pad)
        side = max(r - l, b - t)
        cx, cy = (l + r) // 2, (t + b) // 2
        half = side // 2
        l, r = cx - half, cx + half
        t, b = cy - half, cy + half
        l = max(0, l)
        t = max(0, t)
        r = min(out.width, r)
        b = min(out.height, b)
        out = out.crop((l, t, r, b))

    out.save(out_path)


def cover_resize(im, w, h):
    src_ratio = im.width / im.height
    dst_ratio = w / h
    if src_ratio > dst_ratio:
        new_h = h
        new_w = int(h * src_ratio)
    else:
        new_w = w
        new_h = int(w / src_ratio)
    im = im.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - w) // 2
    top = (new_h - h) // 2
    return im.crop((left, top, left + w, top + h))


def make_gradient_mask(w, h, kind):
    """Build an alpha mask (0..255) describing how strong the dark overlay is."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = xx / w
    yn = yy / h

    if kind == "content-left":
        # Strong dark panel on the left two-thirds for text, lighter on the right
        # so the image itself stays visible; extra depth at the very bottom.
        base = np.full((h, w), 92.0, dtype=np.float32)
        left = np.clip(1.0 - (xn - 0.02) / 0.66, 0.0, 1.0) ** 1.15
        left_alpha = left * 235.0
        bottom = np.clip((yn - 0.72) / 0.28, 0.0, 1.0) ** 1.3
        bottom_alpha = bottom * 150.0
        top = np.clip(1.0 - yn / 0.22, 0.0, 1.0) ** 1.4
        top_alpha = top * 90.0
        alpha = np.maximum.reduce([base, left_alpha, bottom_alpha, top_alpha])
    elif kind == "divider":
        base = np.full((h, w), 150.0, dtype=np.float32)
        cx, cy = 0.5, 0.48
        dist = np.sqrt((xn - cx) ** 2 * 1.1 + (yn - cy) ** 2)
        vignette = np.clip(dist / 0.75, 0, 1) ** 1.6 * 90.0
        bottom = np.clip((yn - 0.55) / 0.45, 0.0, 1.0) ** 1.2 * 90.0
        # Extra dark patch behind the top-left "SECTION NN" kicker label so it
        # stays legible even over busy/high-contrast source imagery.
        kicker_x = np.clip(1.0 - xn / 0.34, 0.0, 1.0)
        kicker_y = np.clip(1.0 - yn / 0.17, 0.0, 1.0)
        kicker = (kicker_x * kicker_y) ** 0.8 * 225.0
        alpha = np.maximum.reduce([base, vignette, bottom, kicker])
    elif kind == "title":
        base = np.full((h, w), 70.0, dtype=np.float32)
        bottom = np.clip((yn - 0.30) / 0.70, 0.0, 1.0) ** 1.25 * 205.0
        top = np.clip(1.0 - yn / 0.28, 0.0, 1.0) ** 1.5 * 120.0
        alpha = np.maximum.reduce([base, bottom, top])
    else:
        alpha = np.full((h, w), 120.0, dtype=np.float32)

    return np.clip(alpha, 0, 255).astype(np.uint8)


def process_background(name, kind, out_name):
    path = os.path.join(BG_SRC, f"{name}.png")
    im = Image.open(path).convert("RGB")
    im = cover_resize(im, SLIDE_W, SLIDE_H)
    arr = np.asarray(im).astype(np.float32)

    alpha = make_gradient_mask(SLIDE_W, SLIDE_H, kind).astype(np.float32) / 255.0
    overlay = np.array(OVERLAY_RGB, dtype=np.float32)

    out_arr = arr * (1 - alpha[:, :, None]) + overlay[None, None, :] * alpha[:, :, None]
    out_arr = np.clip(out_arr, 0, 255).astype(np.uint8)

    out = Image.fromarray(out_arr, mode="RGB")
    out.save(os.path.join(BG_OUT, out_name), quality=92)


def main():
    for fname in sorted(os.listdir(ICONS_SRC)):
        if not fname.endswith(".png"):
            continue
        process_icon(os.path.join(ICONS_SRC, fname), os.path.join(ICONS_OUT, fname))
    print(f"Processed {len(os.listdir(ICONS_OUT))} icons -> {ICONS_OUT}")

    bg_names = [f[:-4] for f in sorted(os.listdir(BG_SRC)) if f.endswith(".png")]
    for name in bg_names:
        process_background(name, "content-left", f"{name}__content.jpg")
        process_background(name, "divider", f"{name}__divider.jpg")
        process_background(name, "title", f"{name}__title.jpg")
    print(f"Processed {len(bg_names)} backgrounds x3 variants -> {BG_OUT}")


if __name__ == "__main__":
    main()

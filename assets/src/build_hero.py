#!/usr/bin/env python3
"""Compose the figure-forge-sr hero from the AI-generated masters.

The hero must sit on the page background without a colour plate of its own, so
this script builds a transparent RGBA hero out of five layers:

1. matte      — the armoured figure is cut out of the light master with the
                matte produced by rembg (isnet-anime); the same matte is reused
                on the dark master, which shares the composition.
2. panel      — the holographic panel is keyed out of each master with a soft
                cyan-ness key, so it stays translucent on any background.
3. bench      — the forge bench and its sparks are keyed out of the bottom
                strip (cream key on the light master, reused on the dark one).
4. decoration — dot grid, corner brackets, a reactor ring behind the figure,
                floating pixel cubes and hex armour plates; line art only, no
                background fill.
5. type       — the "FIGURE / FORGE-SR" lockup, a vertical spec strip and two
                rotated chips. Text is drawn here (Russo One and Inter, both SIL
                OFL), never by the image model, in colours that keep contrast
                on the page background.

    python3 assets/src/build_hero.py --light hero-light.png --dark hero-dark.png \
        --matte cut-light.png --fonts /path/to/fonts --out assets/illustration

Masters, matte and fonts are not committed; only the two WebP files are.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

THEMES = {
    "light": {
        "plate": (245, 235, 215),
        "ink": "#16233A", "muted": "#5B6777",
        "cyan": "#17A398", "gold": "#C98A16", "crimson": "#C9382B",
        "figure": ("#1B2A44", "#16233A"),
        "forge": ("#D8432F", "#B5301F"),
        "sr": ("#C98A16", "#A86F0C"),
        "bar": ("#17A398", "#E0A32E"),
        "chip_fill": "#E0A32E", "chip_text": "#16233A",
        "shadow": (22, 35, 58, 80),
    },
    "dark": {
        "plate": (13, 17, 23),
        "ink": "#F2E7D4", "muted": "#9AA7B5",
        "cyan": "#4FE0D2", "gold": "#F5C451", "crimson": "#E55645",
        "figure": ("#FFFFFF", "#E6DAC4"),
        "forge": ("#FF7A5C", "#E55645"),
        "sr": ("#7FF0E2", "#3CC9BC"),
        "bar": ("#4FE0D2", "#F5C451"),
        "chip_fill": "#F5C451", "chip_text": "#0D1117",
        "shadow": (0, 0, 0, 160),
    },
}

# lockup geometry, as fractions of the canvas
LOCK_X = 0.045
LOCK_Y = 0.030
LOCK_SIZE = 0.056
SKEW = 0.20


def hex_rgb(value: str):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def gradient(size, top: str, bottom: str) -> Image.Image:
    w, h = size
    t = np.linspace(0.0, 1.0, h)[:, None, None]
    c1 = np.array(hex_rgb(top), dtype=float)[None, None, :]
    c2 = np.array(hex_rgb(bottom), dtype=float)[None, None, :]
    arr = np.repeat(c1 * (1 - t) + c2 * t, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def text_mask(text: str, font, canvas_h: int, pad: int = 24, tracking: float = 0.0) -> Image.Image:
    """Mask of a text run drawn on a common baseline, with optional tracking."""
    if tracking:
        widths = [font.getlength(ch) for ch in text]
        total = int(sum(widths) + tracking * font.size * max(0, len(text) - 1)) + pad * 2
        mask = Image.new("L", (total, canvas_h), 0)
        d = ImageDraw.Draw(mask)
        x = pad
        for ch, w in zip(text, widths):
            d.text((x, canvas_h - pad), ch, font=font, fill=255, anchor="ls")
            x += w + tracking * font.size
        return mask
    bbox = font.getbbox(text, anchor="ls")
    width = int(bbox[2] - bbox[0]) + pad * 2
    mask = Image.new("L", (width, canvas_h), 0)
    ImageDraw.Draw(mask).text((pad - bbox[0], canvas_h - pad), text, font=font, fill=255, anchor="ls")
    return mask


# ------------------------------------------------------------------ layers ---
def panel_layer(master: Image.Image, theme_name: str) -> Image.Image:
    """Soft cyan key: keeps the holographic panel, drops the background plate."""
    arr = np.asarray(master.convert("RGB")).astype(np.float32)
    h, w = arr.shape[:2]
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    cyan = (g + b) / 2.0 - r
    alpha = np.clip((cyan - 6.0) / 46.0, 0.0, 1.0)
    if theme_name == "dark":
        alpha = alpha * np.clip((np.maximum(g, b) - 48.0) / 60.0, 0.0, 1.0)
    ys, xs = np.mgrid[0:h, 0:w]
    region = ((xs > 0.14 * w) & (xs < 0.50 * w) & (ys > 0.20 * h) & (ys < 0.86 * h)).astype(np.float32)
    alpha = np.asarray(Image.fromarray((alpha * region * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
    return Image.fromarray(np.dstack([arr.astype(np.uint8), alpha]), "RGBA")


def bench_alpha(light_master: Image.Image) -> Image.Image:
    """Cream key on the bottom strip of the light master (reused on the dark one)."""
    arr = np.asarray(light_master.convert("RGB")).astype(np.float32)
    h, w = arr.shape[:2]
    plate = np.array(THEMES["light"]["plate"], dtype=np.float32)
    dist = np.abs(arr - plate).sum(axis=2)
    alpha = np.clip((dist - 60.0) / 70.0, 0.0, 1.0)
    ys = np.arange(h) / h
    xs = np.arange(w) / w
    ramp_y = np.clip((ys - 0.80) / 0.07, 0.0, 1.0)
    ramp_y = ramp_y * ramp_y * (3 - 2 * ramp_y)
    ramp_x = np.minimum(np.clip((xs - 0.05) / 0.09, 0.0, 1.0), np.clip((1.0 - xs) / 0.05, 0.0, 1.0))
    region = np.outer(ramp_y, ramp_x).astype(np.float32)
    alpha = alpha * region
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)))
    return Image.fromarray(alpha, "L")


def decorations(theme: dict, w: int, h: int) -> Image.Image:
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ink = hex_rgb(theme["ink"])
    cyan = hex_rgb(theme["cyan"])
    gold = hex_rgb(theme["gold"])
    crimson = hex_rgb(theme["crimson"])

    # sparse dot grid in the empty areas
    step = round(w * 0.036)
    for gy in range(step, h, step):
        for gx in range(step, w, step):
            if 0.13 * w < gx < 0.60 * w and gy > 0.34 * h:
                continue  # keep the panel area clean
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=ink + (60,))

    # corner brackets
    arm, pad, sw = round(w * 0.034), round(w * 0.014), max(5, round(w * 0.0024))
    for cx, cy, sx, sy in ((pad, pad, 1, 1), (w - pad, pad, -1, 1), (pad, h - pad, 1, -1), (w - pad, h - pad, -1, -1)):
        d.line([cx, cy, cx + sx * arm, cy], fill=cyan + (200,), width=sw)
        d.line([cx, cy, cx, cy + sy * arm], fill=cyan + (200,), width=sw)

    # reactor ring behind the figure
    rcx, rcy = 0.715 * w, 0.47 * h
    for radius, width, opacity in ((0.405 * h, 6, 120), (0.340 * h, 3, 90)):
        d.ellipse([rcx - radius, rcy - radius, rcx + radius, rcy + radius], outline=cyan + (opacity,), width=width)
    for k in range(36):
        ang = math.radians(k * 10)
        x1, y1 = rcx + math.cos(ang) * 0.352 * h, rcy + math.sin(ang) * 0.352 * h
        x2, y2 = rcx + math.cos(ang) * 0.392 * h, rcy + math.sin(ang) * 0.392 * h
        d.line([x1, y1, x2, y2], fill=cyan + (90,), width=3)

    # floating pixel cubes
    cubes = [
        (0.070, 0.370, 30, 12, cyan), (0.115, 0.520, 22, -18, gold), (0.052, 0.655, 26, 8, crimson),
        (0.420, 0.070, 24, 20, cyan), (0.520, 0.125, 18, -12, gold), (0.860, 0.220, 20, 16, crimson),
        (0.930, 0.100, 28, -8, cyan), (0.095, 0.860, 26, 14, gold), (0.560, 0.960, 20, -16, cyan),
        (0.330, 0.075, 16, 6, crimson), (0.150, 0.145, 18, -22, cyan),
    ]
    for fx, fy, size, rot, color in cubes:
        tile = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.rounded_rectangle([size // 2, size // 2, size // 2 + size, size // 2 + size],
                             radius=max(3, size // 5), fill=color + (235,), outline=ink + (150,), width=3)
        tile = tile.rotate(rot, resample=Image.BICUBIC)
        layer.alpha_composite(tile, (round(fx * w) - size, round(fy * h) - size))

    # hex armour plates
    for fx, fy, r, color in ((0.925, 0.085, 58, crimson), (0.960, 0.175, 44, gold), (0.885, 0.180, 38, crimson),
                             (0.055, 0.885, 52, crimson), (0.110, 0.935, 40, gold)):
        cx, cy = fx * w, fy * h
        pts = [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        d.polygon(pts, fill=color + (230,), outline=ink + (160,))
        inner = [(cx + r * 0.55 * math.cos(math.radians(60 * k + 30)), cy + r * 0.55 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
        d.line(inner + [inner[0]], fill=ink + (140,), width=3)
    return layer


def chip(text: str, font, theme: dict, pad_x: int, pad_y: int) -> Image.Image:
    bbox = font.getbbox(text, anchor="ls")
    w = int(bbox[2] - bbox[0]) + pad_x * 2
    h = int(font.size * 1.25) + pad_y * 2
    img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, w + 4, h + 4], radius=h // 2,
                        fill=hex_rgb(theme["chip_fill"]) + (255,), outline=hex_rgb(theme["ink"]) + (220,), width=4)
    d.text((4 + pad_x, 4 + pad_y + int(font.size * 0.98)), text, font=font,
           fill=hex_rgb(theme["chip_text"]) + (255,), anchor="ls")
    return img


def type_layer(theme: dict, fonts: dict, w: int, h: int) -> Image.Image:
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    size = round(w * LOCK_SIZE)
    pad = 24

    def measure(sz):
        f = ImageFont.truetype(str(fonts["display"]), sz)
        line_h = int(sz * 1.5) + pad * 2
        return f, line_h, [text_mask(t, f, line_h, pad).size[0] - pad * 2 for t in ("FIGURE", "FORGE", "-SR")]

    font, line_h, ws = measure(size)
    longest = max(ws[0], ws[1] + ws[2] + int(size * 0.03))
    lw, lh = round(w * 0.50), round(h * 0.27)
    x0 = round(size * 0.42)
    budget = lw - x0 - int(abs(SKEW) * lh) - round(size * 1.3)
    if longest > budget:
        size = round(size * budget / longest)
        font, line_h, ws = measure(size)

    y1, y2 = round(lh * 0.42), round(lh * 0.90)
    lock = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    x = x0
    for text, colors, baseline in (("FIGURE", theme["figure"], y1), ("FORGE", theme["forge"], y2), ("-SR", theme["sr"], y2)):
        if text == "FORGE":
            x = x0
        mask = text_mask(text, font, line_h, pad)
        lock.paste(gradient(mask.size, *colors).convert("RGBA"), (x, baseline - (line_h - pad)), mask)
        x += mask.size[0] - pad * 2 + (int(size * 0.03) if text == "FORGE" else 0)

    bar_w = max(8, round(size * 0.085))
    bar_x = x0 - round(size * 0.36)
    bar_top = y1 - round(size * 0.74)
    bar = gradient((bar_w, y2 - bar_top), *theme["bar"]).convert("RGBA")
    bar_mask = Image.new("L", (bar_w, y2 - bar_top), 0)
    ImageDraw.Draw(bar_mask).rounded_rectangle([0, 0, bar_w - 1, y2 - bar_top - 1], radius=bar_w // 2, fill=255)
    lock.paste(bar, (bar_x, bar_top), bar_mask)

    r = round(size * 0.40)
    cx = x0 + ws[0] + round(size * 0.62)
    cy = y1 - round(size * 0.30)
    badge = Image.new("RGBA", (r * 2 + 8, r * 2 + 8), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.ellipse([4, 4, r * 2 + 4, r * 2 + 4], fill=hex_rgb(theme["gold"]) + (255,),
               outline=hex_rgb(theme["ink"]) + (220,), width=max(3, r // 9))
    bfont = ImageFont.truetype(str(fonts["display"]), round(size * 0.44))
    bd.text((r + 4, r + 4), "4×", font=bfont, fill=hex_rgb(theme["chip_text"]) + (255,), anchor="mm")
    lock.alpha_composite(badge, (cx - r - 4, cy - r - 4))

    k = abs(SKEW)
    lock = lock.transform((lw, lh), Image.AFFINE, (1, k, -k * lh, 0, 1, 0), resample=Image.BICUBIC)

    alpha = lock.getchannel("A")
    shadow = Image.new("RGBA", lock.size, theme["shadow"][:3] + (0,))
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(size * 0.05)).point(lambda v: int(v * theme["shadow"][3] / 255)))
    ox, oy = round(w * LOCK_X) - round(size * 0.30), round(h * LOCK_Y)
    layer.alpha_composite(shadow, (ox + round(size * 0.035), oy + round(size * 0.045)))
    layer.alpha_composite(lock, (ox, oy))

    # vertical spec strip on the left edge
    strip_font = ImageFont.truetype(str(fonts["text"]), round(w * 0.0145))
    try:
        strip_font.set_variation_by_axes([600])
    except Exception:
        pass
    strip_text = "4× SUPER-RESOLUTION · VECTOR LABELS · LOSSLESS PNG"
    strip_mask = text_mask(strip_text, strip_font, int(strip_font.size * 1.8) + 40, 20, tracking=0.14)
    strip = Image.new("RGBA", strip_mask.size, hex_rgb(theme["muted"]) + (0,))
    strip.putalpha(strip_mask.point(lambda v: int(v * 0.78)))
    strip = strip.rotate(90, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(strip, (round(w * 0.010), round(h * 0.965) - strip.size[1]))

    # rotated chips
    chip_font = ImageFont.truetype(str(fonts["text"]), round(w * 0.0190))
    try:
        chip_font.set_variation_by_axes([700])
    except Exception:
        pass
    c1 = chip("4× SR", chip_font, theme, pad_x=round(w * 0.010), pad_y=round(w * 0.004))
    layer.alpha_composite(c1.rotate(10, expand=True, resample=Image.BICUBIC),
                          (round(w * 0.445), round(h * 0.205)))
    c2 = chip("RGBA ✓", chip_font, theme, pad_x=round(w * 0.010), pad_y=round(w * 0.004))
    layer.alpha_composite(c2.rotate(8, expand=True, resample=Image.BICUBIC),
                          (round(w * 0.058), round(h * 0.735)))
    return layer


def build(theme_name: str, light: Image.Image, dark: Image.Image, matte: Image.Image,
          bench: Image.Image, fonts: dict, out: Path) -> None:
    theme = THEMES[theme_name]
    master = light if theme_name == "light" else dark
    w, h = master.size

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(decorations(theme, w, h))
    canvas.alpha_composite(panel_layer(master, theme_name))

    figure = master.convert("RGBA")
    figure.putalpha(matte.getchannel("A"))
    canvas.alpha_composite(figure)

    bench_layer = master.convert("RGBA")
    bench_layer.putalpha(bench)
    canvas.alpha_composite(bench_layer)

    canvas.alpha_composite(type_layer(theme, fonts, w, h))

    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=92, method=6)
    print(f"{out}  {canvas.size}  {out.stat().st_size / 1024:.0f} KB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--light", required=True, help="light master PNG")
    ap.add_argument("--dark", required=True, help="dark master PNG")
    ap.add_argument("--matte", required=True, help="RGBA cut-out of the light master (rembg isnet-anime)")
    ap.add_argument("--fonts", required=True, help="directory with RussoOne-Regular.ttf and Inter-VF.ttf")
    ap.add_argument("--out", default="assets/illustration")
    args = ap.parse_args()

    light = Image.open(args.light).convert("RGB")
    dark = Image.open(args.dark).convert("RGB")
    matte = Image.open(args.matte).convert("RGBA")
    bench = bench_alpha(light)
    fdir = Path(args.fonts)
    fonts = {
        "display": fdir / "RussoOne-Regular.ttf",
        "text": fdir / "Inter-VF.ttf",
    }
    out = Path(args.out)
    build("light", light, dark, matte, bench, fonts, out / "hero.webp")
    build("dark", light, dark, matte, bench, fonts, out / "hero-dark.webp")


if __name__ == "__main__":
    main()

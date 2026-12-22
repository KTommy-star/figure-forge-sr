#!/usr/bin/env python3
"""Build the editorial SVG assets for figure-forge-sr.

Every asset is hand-composed geometry rendered twice (light + dark tokens).
Typography is outlined with fontTools, so the exported files contain no
<text> nodes and no font dependency.

    python3 assets/src/build_art.py --fonts /path/to/fonts --out assets/editorial

Fonts are not committed: pass a directory that contains Inter-VF.ttf,
Fraunces-Display.ttf and JetBrainsMono-VF.ttf (all SIL OFL).
The output is deterministic — the same input always produces the same bytes.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from artlib import Art, Outliner

LIGHT = {
    "name": "light",
    "ink": "#16233A", "detail": "#16233A",
    "card": "#FFFDF7", "card2": "#FFF3DC", "paper": "#FFFCF5",
    "red": "#C9382B", "red_deep": "#9E2A20",
    "gold": "#E0A32E", "gold_deep": "#B77E14",
    "cyan": "#17A398", "cyan_soft": "#9FE3DA",
    "glow": "#FFF0B8", "muted": "#6B7785", "shadow": "#E8DFCC",
    "badge_text": "#FFFFFF",
}

DARK = {
    "name": "dark",
    "ink": "#F2E7D4", "detail": "#16233A",
    "card": "#14202E", "card2": "#1B2B3D", "paper": "#F6EBD6",
    "red": "#E55645", "red_deep": "#B93D30",
    "gold": "#F5C451", "gold_deep": "#C9942A",
    "cyan": "#4FE0D2", "cyan_soft": "#2A8C84",
    "glow": "#FFF0B8", "muted": "#9AA7B5", "shadow": "#070C12",
    "badge_text": "#FFFFFF",
}

PALETTES = {"light": LIGHT, "dark": DARK}


# ---------------------------------------------------------------- motifs ---
def card(a: Art, p: dict, x, y, w, h, *, rx=20, fill=None):
    a.rect(x + 6, y + 8, w, h, rx=rx, fill=p["shadow"])
    a.rect(x, y, w, h, rx=rx, fill=fill or p["card"], stroke="ink", sw=3.0)


def badge(a: Art, p: dict, F: dict, cx, cy, num):
    a.circle(cx, cy, 17, fill=p["red"], stroke="ink", sw=2.6)
    a.text(F["text"], str(num), 20, cx, cy + 7, p["badge_text"], anchor="middle")


def sparkle(a: Art, p: dict, cx, cy, r, fill=None, rot=0):
    b = r * 0.26
    pts = [(0, -r), (b, -b), (r, 0), (b, b), (0, r), (-b, b), (-r, 0), (-b, -b)]
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    d = []
    for i, (x, y) in enumerate(pts):
        xr, yr = x * ca - y * sa + cx, x * sa + y * ca + cy
        d.append(("M" if i == 0 else "L") + f" {xr:.2f} {yr:.2f}")
    a.path(" ".join(d) + " Z", fill or p["gold"], "ink", 2.0)


def check(a: Art, p: dict, cx, cy, s, stroke="ink", sw=3.4):
    a.path(f"M {cx - s} {cy} L {cx - s * 0.25} {cy + s * 0.7} L {cx + s} {cy - s * 0.75}",
           "none", stroke, sw)


def reactor(a: Art, p: dict, cx, cy, r=38):
    """Circular chest-reactor motif: halo, armour ring, segmented ring, core."""
    a.circle(cx, cy, r * 1.62, fill=p["cyan"], opacity=0.14)
    a.circle(cx, cy, r, fill=p["card"], stroke="ink", sw=3.0)
    a.circle(cx, cy, r * 0.76, fill=p["gold"], stroke="ink", sw=2.6)
    a.circle(cx, cy, r * 0.44, fill=p["glow"], stroke="ink", sw=2.4)
    for k in range(6):
        ang = math.radians(k * 60)
        x1, y1 = cx + math.cos(ang) * r * 0.50, cy + math.sin(ang) * r * 0.50
        x2, y2 = cx + math.cos(ang) * r * 0.70, cy + math.sin(ang) * r * 0.70
        a.line(x1, y1, x2, y2, "ink", 2.2)


def hexplate(a: Art, p: dict, cx, cy, r, fill=None, sw=2.6, rot=30):
    """One nano-armour plate: a hexagon with an inset panel line."""
    pts = [(cx + r * math.cos(math.radians(60 * k + rot)),
            cy + r * math.sin(math.radians(60 * k + rot))) for k in range(6)]
    a.poly(pts, fill=fill or p["red"], stroke="ink", sw=sw)
    inner = [(cx + r * 0.55 * math.cos(math.radians(60 * k + rot)),
              cy + r * 0.55 * math.sin(math.radians(60 * k + rot))) for k in range(6)]
    a.poly(inner, fill="none", stroke="ink", sw=1.8)


def nano_tiles(a: Art, p: dict, tiles):
    """Small armour tiles converging on a target; each item is (x, y, size, rot, fill)."""
    for x, y, size, rot, fill in tiles:
        a.rect(x - size / 2, y - size / 2, size, size, rx=size * 0.22,
               fill=fill or p["cyan"], stroke="ink", sw=1.6,
               transform=f"rotate({rot} {x} {y})")


def seal(a: Art, p: dict, cx, cy, r=26):
    a.circle(cx, cy, r + 6, fill=p["gold"], opacity=0.22)
    a.circle(cx, cy, r, fill=p["gold"], stroke="ink", sw=2.8)
    check(a, p, cx, cy, r * 0.42, p["ink"], 3.6)


# ----------------------------------------------------------------- icons ---
def icon_input(a: Art, p: dict, cx, cy):
    x, y, w, h = cx - 68, cy - 52, 136, 104
    a.rect(x, y, w, h, rx=10, fill=p["paper"], stroke="detail", sw=2.6)
    a.line(x + 14, y + h - 20, x + w - 14, y + h - 20, "detail", 2.2)
    for i, bh in enumerate([26, 46, 36, 60]):
        a.rect(x + 20 + i * 26, y + h - 22 - bh, 16, bh, rx=3,
               fill=p["cyan"] if i % 2 == 0 else p["gold"], stroke="detail", sw=2.0)


def icon_upscale(a: Art, p: dict, cx, cy):
    for i in range(3):
        for j in range(3):
            a.rect(cx - 70 + i * 18, cy - 27 + j * 18, 16, 16, rx=3,
                   fill=p["cyan_soft"], stroke="ink", sw=2.0)
    a.line(cx - 10, cy, cx + 8, cy, "ink", 3.2)
    a.poly([(cx + 4, cy - 9), (cx + 17, cy), (cx + 4, cy + 9)], fill=p["ink"], stroke="ink", sw=2.6)
    for i in range(5):
        for j in range(5):
            a.rect(cx + 26 + i * 10, cy - 25 + j * 10, 8, 8, rx=1.5,
                   fill=p["cyan"], stroke="ink", sw=1.4)


def icon_labels(a: Art, p: dict, cx, cy, F: dict):
    x, y, w, h = cx - 68, cy - 52, 136, 104
    a.rect(x, y, w, h, rx=10, fill=p["paper"], stroke="detail", sw=2.6)
    a.text(F["display"], "Aa", 44, x + 16, y + 56, p["red"])
    a.rect(x + 84, y + 24, 38, 9, rx=4.5, fill=p["detail"], opacity=0.85)
    a.rect(x + 84, y + 40, 28, 9, rx=4.5, fill=p["detail"], opacity=0.55)
    a.line(x + 12, y + 66, x + w - 12, y + 66, "detail", 2.0, dash="6 7")
    a.line(x + 16, y + 76, x + 16, y + 94, p["cyan"], 2.6)
    a.line(x + 8, y + 84, x + 24, y + 84, p["cyan"], 2.6)


def icon_verify(a: Art, p: dict, cx, cy, F: dict):
    a.rect(cx - 70, cy - 46, 72, 72, rx=8, fill=p["paper"], stroke="detail", sw=2.6)
    a.rect(cx - 2, cy - 6, 72, 72, rx=8, fill=p["paper"], stroke="detail", sw=2.6)
    for i, bh in enumerate([18, 30, 24]):
        a.rect(cx - 58 + i * 18, cy - 20 - bh + 30, 11, bh, rx=2, fill=p["cyan"], stroke="detail", sw=1.6)
        a.rect(cx + 10 + i * 18, cy + 20 - bh + 30, 11, bh, rx=2, fill=p["cyan"], stroke="detail", sw=1.6)
    seal(a, p, cx + 54, cy - 40, 20)


# ---------------------------------------------------------------- scenes ---
def scene_pipeline(p: dict, F: dict) -> str:
    a = Art(1200, 400, p, "figure-forge-sr 流水线：输入 PNG、4× 超分、矢量文字重排、无损压缩与逐像素核验（编辑示意图，非实验数据）")
    a.rect(44, 228, 946, 14, rx=7, fill=p["cyan"], opacity=0.16)
    a.rect(44, 233, 946, 4, rx=2, fill=p["cyan"])
    xs = [135, 365, 595, 825]
    for i, x in enumerate(xs):
        card(a, p, x - 85, 140, 170, 176)
        badge(a, p, F, x - 63, 162, i + 1)
    icon_input(a, p, xs[0], 240)
    icon_upscale(a, p, xs[1], 240)
    icon_labels(a, p, xs[2], 240, F)
    icon_verify(a, p, xs[3], 240, F)
    for x, s in zip(xs, ["Input PNG", "4× upscale", "Vector labels", "Lossless + verify"]):
        a.text(F["text"], s, 22, x, 360, "ink", anchor="middle")
    hexplate(a, p, 1118, 176, 30, p["red"])
    hexplate(a, p, 1150, 240, 24, p["gold"])
    hexplate(a, p, 1112, 302, 22, p["red_deep"])
    reactor(a, p, 1032, 240, 38)
    nano_tiles(a, p, [
        (940, 206, 12, 12, p["cyan"]), (958, 268, 10, -18, p["cyan_soft"]),
        (966, 190, 8, 28, p["cyan"]), (976, 288, 9, 8, p["cyan"]),
        (1090, 208, 9, 20, p["cyan_soft"]), (1086, 276, 8, -12, p["cyan"]),
    ])
    sparkle(a, p, 1136, 122, 12)
    sparkle(a, p, 1066, 348, 9, p["cyan"])
    return a.render()


def scene_labels(p: dict, F: dict) -> str:
    a = Art(1200, 360, p, "文字重排：去字底图 + layout.json 文字层，在最终分辨率合成（编辑示意图，非实验数据）")
    # station 1 — clean base image
    card(a, p, 60, 70, 260, 190)
    a.rect(84, 96, 212, 138, rx=10, fill=p["paper"], stroke="detail", sw=2.6)
    for i, bx in enumerate([104, 176, 248]):
        a.rect(bx, 122, 44, 30, rx=6, fill=p["paper"], stroke="detail", sw=2.2, dash="5 6")
        a.rect(bx, 176, 44, 30, rx=6, fill=p["paper"], stroke="detail", sw=2.2, dash="5 6")
        a.line(bx + 22, 152, bx + 22, 176, "detail", 2.2)
    a.text(F["text"], "Clean base", 22, 190, 302, "ink", anchor="middle")

    # station 2 — layout.json
    card(a, p, 410, 70, 270, 190, fill=p["card2"])
    for i, s in enumerate(['{"x":500,"y":48,', '"size":30,"text":', '"Select shape"}']):
        a.text(F["mono"], s, 19, 432, 122 + i * 34, p["ink"])
    a.line(432, 232, 656, 232, "ink", 2.0, dash="6 7")
    a.text(F["text"], "layout.json", 22, 545, 302, "ink", anchor="middle")

    # station 3 — 4x output
    card(a, p, 770, 50, 350, 230)
    a.rect(796, 104, 298, 150, rx=10, fill=p["paper"], stroke="detail", sw=2.6)
    for i, bx in enumerate([818, 900, 982]):
        a.rect(bx, 118, 54, 34, rx=6, fill=p["cyan"], stroke="detail", sw=2.2)
        a.rect(bx, 178, 54, 34, rx=6, fill=p["gold"], stroke="detail", sw=2.2)
        a.line(bx + 27, 152, bx + 27, 178, "detail", 2.2)
    a.rect(818, 224, 54, 10, rx=5, fill=p["detail"], opacity=0.85)
    a.rect(900, 224, 40, 10, rx=5, fill=p["detail"], opacity=0.55)
    a.rect(982, 224, 54, 10, rx=5, fill=p["detail"], opacity=0.85)
    a.text(F["text"], "4×", 30, 1094, 92, p["red"], anchor="end")
    a.text(F["text"], "4× output", 22, 945, 322, "ink", anchor="middle")

    # connectors, each hop powered by a small reactor hub
    for x1, x2 in ((326, 404), (686, 764)):
        a.line(x1, 165, x2, 165, p["cyan"], 3.2)
        a.poly([(x2 - 12, 155), (x2, 165), (x2 - 12, 175)], fill=p["cyan"], stroke=p["cyan"], sw=2.6)
        reactor(a, p, (x1 + x2) / 2 - 4, 165, 12)
    nano_tiles(a, p, [
        (352, 120, 9, 14, p["cyan"]), (376, 212, 8, -20, p["cyan_soft"]),
        (712, 118, 9, -12, p["cyan"]), (736, 214, 8, 22, p["cyan_soft"]),
    ])
    sparkle(a, p, 1136, 40, 10)
    sparkle(a, p, 36, 30, 8, p["cyan"])
    return a.render()


def scene_closing(p: dict, F: dict) -> str:
    a = Art(1000, 264, p, "通过逐像素核验的 PNG 与聚拢成装甲的纳米单元（编辑插画，非实验数据）")
    a.rect(60, 216, 880, 12, rx=6, fill=p["cyan"], opacity=0.16)
    a.rect(60, 220, 880, 4, rx=2, fill=p["cyan"])
    card(a, p, 96, 40, 250, 150)
    a.rect(120, 64, 202, 102, rx=10, fill=p["paper"], stroke="detail", sw=2.6)
    for i, bh in enumerate([28, 52, 40, 66]):
        a.rect(140 + i * 40, 148 - bh, 24, bh, rx=4,
               fill=p["cyan"] if i % 2 == 0 else p["gold"], stroke="detail", sw=2.0)
    a.line(132, 148, 308, 148, "detail", 2.2)
    seal(a, p, 340, 46, 24)

    hexplate(a, p, 838, 92, 34, p["red"])
    hexplate(a, p, 884, 158, 26, p["gold"])
    hexplate(a, p, 826, 176, 22, p["red_deep"])
    reactor(a, p, 640, 124, 52)
    nano_tiles(a, p, [
        (742, 92, 12, 16, p["cyan"]), (760, 152, 10, -22, p["cyan_soft"]),
        (716, 190, 9, 30, p["cyan"]), (552, 76, 10, -14, p["cyan_soft"]),
        (540, 176, 9, 18, p["cyan"]), (700, 46, 8, 8, p["cyan"]),
    ])
    sparkle(a, p, 946, 60, 12)
    sparkle(a, p, 468, 30, 9, p["cyan"])
    return a.render()


SCENES = {
    "pipeline": scene_pipeline,
    "labels": scene_labels,
    "closing": scene_closing,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", required=True, help="directory with Inter-VF.ttf, Fraunces-Display.ttf, JetBrainsMono-VF.ttf")
    ap.add_argument("--out", default="assets/editorial")
    args = ap.parse_args()

    fdir = Path(args.fonts)
    F = {
        "display": Outliner(fdir / "Fraunces-Display.ttf", wght=600),
        "text": Outliner(fdir / "Inter-VF.ttf", wght=600),
        "mono": Outliner(fdir / "JetBrainsMono-VF.ttf", wght=500),
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, scene in SCENES.items():
        for theme, p in PALETTES.items():
            suffix = "-dark" if theme == "dark" else ""
            path = out / f"{name}{suffix}.svg"
            path.write_text(scene(p, F), encoding="utf-8")
            print(f"{path}  {path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

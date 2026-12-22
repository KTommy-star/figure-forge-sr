"""Minimal illustration toolkit for the figure-forge-sr README art.

All geometry is hand-composed. Typography is converted to outlined paths
(Inter / Fraunces / JetBrains Mono, all SIL OFL) so the exported files carry
no <text> nodes and no font dependency, and every asset stays readable at any
zoom level.

Usage is through build_art.py; this module has no side effects.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def n(v: float) -> str:
    """Compact number formatting for path coordinates."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return ("%.2f" % v).rstrip("0").rstrip(".")


class Outliner:
    """Convert a text run to a single outlined SVG path."""

    def __init__(self, font_path: str | Path, wght: float | None = None, opsz: float | None = None):
        font = TTFont(str(font_path))
        axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes} if "fvar" in font else {}
        loc = {}
        if "wght" in axes and wght is not None:
            loc["wght"] = max(axes["wght"][0], min(axes["wght"][2], wght))
        if "opsz" in axes and opsz is not None:
            loc["opsz"] = max(axes["opsz"][0], min(axes["opsz"][2], opsz))
        if loc:
            font = instantiateVariableFont(font, loc, inplace=False)
        self.font = font
        self.gs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.upem = font["head"].unitsPerEm
        self.hmtx = font["hmtx"]

    def _layout(self, text: str, size: float, x: float, tracking: float, anchor: str):
        scale = size / self.upem
        names, advances = [], []
        for ch in text:
            gname = self.cmap.get(ord(ch)) or self.cmap.get(ord("?"))
            names.append(gname)
            advances.append(self.hmtx.metrics[gname][0] * scale)
        track = tracking * size
        total = sum(advances) + track * max(0, len(text) - 1)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        return x, names, advances, track

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        _, _, advances, track = self._layout(text, size, 0, tracking, "start")
        return sum(advances) + track * max(0, len(text) - 1)

    def path(self, text: str, size: float, x: float, y: float, tracking: float = 0.0, anchor: str = "start"):
        x0, names, advances, track = self._layout(text, size, x, tracking, anchor)
        scale = size / self.upem
        pen = SVGPathPen(self.gs, ntos=n)
        cursor = x0
        for gname, adv in zip(names, advances):
            self.gs[gname].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
            cursor += adv + track
        return pen.getCommands()


class Art:
    """Accumulates SVG fragments and writes a compact standalone file."""

    def __init__(self, width: int, height: int, palette: dict, label: str):
        self.w, self.h, self.p, self.label = width, height, palette, label
        self.body: list[str] = []
        self._ids = 0

    def uid(self, prefix: str = "id") -> str:
        self._ids += 1
        return f"{prefix}{self._ids}"

    def add(self, fragment: str) -> None:
        self.body.append(fragment)

    # ---- primitives -------------------------------------------------------
    def _stroke(self, stroke, sw, opacity, dash, extra_attrs):
        parts = []
        if stroke and stroke != "none":
            parts += [f'stroke="{stroke}"', f'stroke-width="{n(sw)}"',
                      'stroke-linecap="round"', 'stroke-linejoin="round"']
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        for k, v in extra_attrs.items():
            parts.append(f'{k.replace("_", "-")}="{v}"')
        return parts

    def path(self, d, fill="none", stroke=None, sw=3.0, *, opacity=None, dash=None, **attrs):
        self.add("<path " + " ".join([f'd="{d}"', f'fill="{fill}"'] + self._stroke(stroke, sw, opacity, dash, attrs)) + "/>")

    def line(self, x1, y1, x2, y2, stroke="ink", sw=3.0, *, dash=None, opacity=None):
        self.path(f"M {n(x1)} {n(y1)} L {n(x2)} {n(y2)}", "none", self._c(stroke), sw, opacity=opacity, dash=dash)

    def poly(self, pts, fill="none", stroke="ink", sw=3.0, *, closed=True, opacity=None):
        d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in pts) + (" Z" if closed else "")
        self.path(d, fill, self._c(stroke), sw, opacity=opacity)

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=3.0, *, opacity=None):
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'r="{n(r)}"', f'fill="{fill}"']
        parts += self._stroke(self._c(stroke), sw, opacity, None, {})
        self.add("<circle " + " ".join(parts) + "/>")

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke=None, sw=3.0, *, opacity=None):
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'rx="{n(rx)}"', f'ry="{n(ry)}"', f'fill="{fill}"']
        parts += self._stroke(self._c(stroke), sw, opacity, None, {})
        self.add("<ellipse " + " ".join(parts) + "/>")

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, sw=3.0, *, opacity=None, dash=None, transform=None):
        parts = [f'x="{n(x)}"', f'y="{n(y)}"', f'width="{n(w)}"', f'height="{n(h)}"', f'rx="{n(rx)}"', f'fill="{fill}"']
        parts += self._stroke(self._c(stroke), sw, opacity, dash, {})
        if transform:
            parts.append(f'transform="{transform}"')
        self.add("<rect " + " ".join(parts) + "/>")

    def _c(self, stroke):
        if stroke == "ink":
            return self.p["ink"]
        if stroke == "detail":
            return self.p["detail"]
        return stroke

    def g(self, transform: str | None = None) -> "Group":
        return Group(self, transform)

    # ---- text (always outlined) ------------------------------------------
    def text(self, outliner: Outliner, s: str, size: float, x: float, y: float, fill="ink",
             *, anchor="start", tracking=0.0, opacity=None):
        d = outliner.path(s, size, x, y, tracking, anchor)
        self.path(d, self._c(fill), None, 0, opacity=opacity)

    # ---- output -----------------------------------------------------------
    def render(self) -> str:
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{escape(self.label)}">',
            f"<title>{escape(self.label)}</title>",
        ]
        parts.extend(self.body)
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


class Group:
    def __init__(self, art: Art, transform: str | None = None):
        self.art, self.transform = art, transform

    def __enter__(self):
        self.art.add("<g" + (f' transform="{self.transform}"' if self.transform else "") + ">")
        return self.art

    def __exit__(self, *exc):
        self.art.add("</g>")
        return False

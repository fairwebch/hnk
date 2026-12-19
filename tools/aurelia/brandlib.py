"""Shared helpers for the Aurelia Beauty asset build.

Text is converted to outlines with fontTools, so the logo files never
depend on an installed font.
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
PORTAL = HERE.parent.parent / "aurelia-brand-portal"
ASSETS = PORTAL / "assets"

# Paleta 2 (source of truth: prompt values from Brand Board Paleta 2)
COLORS = [
    # key, hex, name_de, name_en, role_de, role_en
    ("creme", "F4EFE6", "Creme", "Cream", "Hauptfläche, Hintergrund", "Main surface, background"),
    ("sand", "E9E0CF", "Sand", "Sand", "Zweite Fläche, Bänder", "Second surface, bands"),
    ("beige", "DDCDB0", "Beige", "Beige", "Primärfarbe der Marke", "Primary brand colour"),
    ("oliv", "7F7F65", "Olivgrau", "Olive grey", "Akzent, Linien, Details", "Accent, lines, details"),
    ("text", "595C49", "Moos", "Moss", "Fliesstext", "Body text"),
    ("tief", "3A3A2E", "Tiefe", "Depth", "Logo, Titel, dunkle Flächen", "Logo, headings, dark surfaces"),
]
HEX = {k: "#" + h for k, h, *_ in COLORS}


class Face:
    def __init__(self, filename):
        self.font = TTFont(str(FONTS / filename))
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm
        self.cap = self.font["OS/2"].sCapHeight

    def glyph(self, ch):
        return self.cmap[ord(ch)]

    def layout(self, text, size, tracking_em=0.0):
        """Return list of (glyphname, x) and total width without trailing tracking."""
        s = size / self.upm
        x = 0.0
        out = []
        for i, ch in enumerate(text):
            g = self.glyph(ch)
            out.append((g, x))
            x += self.gs[g].width * s
            if i < len(text) - 1:
                x += tracking_em * size
        return out, x

    def path(self, text, size, x0, baseline, tracking_em=0.0):
        """SVG path data for text, baseline at y=baseline (y grows down)."""
        s = size / self.upm
        items, width = self.layout(text, size, tracking_em)
        pen = SVGPathPen(self.gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for g, x in items:
            tp = TransformPen(pen, (s, 0, 0, -s, x0 + x, baseline))
            self.gs[g].draw(tp)
        return pen.getCommands(), width

    def ink_bounds(self, text, size, tracking_em=0.0):
        s = size / self.upm
        items, _ = self.layout(text, size, tracking_em)
        bp = BoundsPen(self.gs)
        for g, x in items:
            self.gs[g].draw(TransformPen(bp, (s, 0, 0, -s, x, 0)))
        return bp.bounds  # xmin, ymin, xmax, ymax with y down


ITALIANA = Face("Italiana-Regular.ttf")
DMSANS = Face("DMSans-Regular.ttf")
DMSANS_MED = Face("DMSans-Medium.ttf")

TAGLINE = "NAILS · LASHES · BROWS · PMU"
TRACK = 0.2  # letter-spacing 0.2em from the brand board
TAG_TRACK = 0.3  # tagline letter-spacing on the board (.bc-sub)


def logo_runs(variant):
    """Text runs of a logo variant: list of (face, text, size, x0, baseline, tracking).

    Coordinates are local, y grows down, origin top-left of the ink box.
    Returns (runs, width, height, cap) where cap is the cap height of the
    Italiana 'A' at the main size (unit for the clear zone).
    """
    main = 100.0
    cap = ITALIANA.cap / ITALIANA.upm * main
    runs = []
    if variant == "horizontal":
        word = "AURELIA BEAUTY"
        b = ITALIANA.ink_bounds(word, main, TRACK)
        runs.append((ITALIANA, word, main, -b[0], cap, TRACK))
        width, height = b[2] - b[0], cap
    elif variant in ("stacked", "stacked_plain"):
        # Brand Board: AURELIA and BEAUTY the same size, line-height 1.1,
        # tagline DM Sans 500 at 0.168 of the logo size, letter-spacing 0.3em,
        # 0.16 below the second line box (values from the board's .bc-logo CSS).
        b1 = ITALIANA.ink_bounds("AURELIA", main, TRACK)
        b2 = ITALIANA.ink_bounds("BEAUTY", main, TRACK)
        w1, w2 = b1[2] - b1[0], b2[2] - b2[0]
        y1 = cap
        y2 = y1 + main * 1.1
        width = max(w1, w2)
        height = y2
        tagrun = None
        if variant == "stacked":
            tag = main * 0.168
            bt = DMSANS_MED.ink_bounds(TAGLINE, tag, TAG_TRACK)
            wt = bt[2] - bt[0]
            y3 = y1 + main * (2.552 - 0.889)
            width = max(width, wt)
            height = y3
            tagrun = (DMSANS_MED, TAGLINE, tag, (width - wt) / 2 - bt[0], y3, TAG_TRACK)
        runs.append((ITALIANA, "AURELIA", main, (width - w1) / 2 - b1[0], y1, TRACK))
        runs.append((ITALIANA, "BEAUTY", main, (width - w2) / 2 - b2[0], y2, TRACK))
        if tagrun:
            runs.append(tagrun)
    elif variant == "monogram":
        size = 100.0
        b = ITALIANA.ink_bounds("A", size)
        gw = b[2] - b[0]
        side = max(gw, cap)
        runs.append((ITALIANA, "A", size, (side - gw) / 2 - b[0], cap + (side - cap) / 2, 0.0))
        width = height = side
    else:
        raise ValueError(variant)
    return runs, width, height, cap


def logo_geometry(variant):
    runs, w, h, cap = logo_runs(variant)
    paths = [face.path(text, size, x0, base, tr)[0] for face, text, size, x0, base, tr in runs]
    return paths, w, h, cap


def logo_svg(variant, color, pad_ratio=0.25, title="Aurelia Beauty", extra_attrs=""):
    """Tight-cropped logo SVG with a small margin (pad_ratio * cap height)."""
    paths, w, h, cap = logo_geometry(variant)
    pad = cap * pad_ratio
    vw, vh = w + 2 * pad, h + 2 * pad
    body = "".join(f'<path d="{d}"/>' for d in paths)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw:.2f} {vh:.2f}" '
        f'width="{vw:.2f}" height="{vh:.2f}" role="img" aria-label="{title}"{extra_attrs}>'
        f"<title>{title}</title>"
        f'<g fill="{color}" transform="translate({pad:.2f} {pad:.2f})">{body}</g></svg>'
    )


def logo_group(variant, color, x, y, target_width=None, target_height=None, anchor="middle"):
    """Logo as a <g> element positioned in another SVG. x is center if anchor=middle."""
    paths, w, h, cap = logo_geometry(variant)
    if target_width:
        s = target_width / w
    else:
        s = target_height / h
    tx = x - (w * s / 2 if anchor == "middle" else 0)
    body = "".join(f'<path d="{d}"/>' for d in paths)
    return f'<g fill="{color}" transform="translate({tx:.2f} {y:.2f}) scale({s:.5f})">{body}</g>', w * s, h * s


def text_group(face, text, size, color, x, baseline, tracking_em=0.0, anchor="start"):
    b = face.ink_bounds(text, size, tracking_em)
    w = b[2] - b[0]
    if anchor == "middle":
        x0 = x - w / 2 - b[0]
    elif anchor == "end":
        x0 = x - w - b[0]
    else:
        x0 = x
    d, _ = face.path(text, size, x0, baseline, tracking_em)
    return f'<path fill="{color}" d="{d}"/>', w

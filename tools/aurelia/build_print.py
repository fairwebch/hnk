"""Print-ready PDFs (CMYK, 3 mm Beschnitt, TrimBox/BleedBox set)."""
import pypdfium2 as pdfium
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.pdfgen import canvas

import brandlib as B
from brandlib import ASSETS, FONTS

BLEED = 3 * mm
pdfmetrics.registerFont(RLFont("Italiana", str(FONTS / "Italiana-Regular.ttf")))
pdfmetrics.registerFont(RLFont("DMSans", str(FONTS / "DMSans-Regular.ttf")))
pdfmetrics.registerFont(RLFont("DMSans-Medium", str(FONTS / "DMSans-Medium.ttf")))

COL = {}
OUT = {"dir": ASSETS / "vorlagen/druck"}


class PDFPathPen(BasePen):
    def __init__(self, glyphSet, path):
        super().__init__(glyphSet)
        self.p = path

    def _moveTo(self, pt):
        self.p.moveTo(*pt)

    def _lineTo(self, pt):
        self.p.lineTo(*pt)

    def _curveToOne(self, p1, p2, p3):
        self.p.curveTo(*p1, *p2, *p3)

    def _closePath(self):
        self.p.close()
CUT = CMYKColorSep(0, 1, 0, 0, spotName="CutContour", density=1)

PHONE = "+41 [Telefon]"
WEB = "[www.domain.ch]"
INSTA = "@[instagram]"


def cmyk(key):
    return COL[key]


class Doc:
    def __init__(self, path, w_mm, h_mm, title):
        self.w, self.h = w_mm * mm, h_mm * mm
        self.c = canvas.Canvas(str(path), pagesize=(self.w + 2 * BLEED, self.h + 2 * BLEED))
        self.c.setTitle(title)
        self.c.setAuthor("Aurelia Beauty")
        self.c.setCreator("Aurelia Beauty Brand Portal")
        self.c.setSubject(f"{w_mm} x {h_mm} mm Endformat, 3 mm Beschnitt, CMYK")
        self.page_setup()

    def page_setup(self):
        c = self.c
        W, H = self.w + 2 * BLEED, self.h + 2 * BLEED
        c.setBleedBox((0, 0, W, H))
        c.setTrimBox((BLEED, BLEED, BLEED + self.w, BLEED + self.h))
        c.setCropBox((0, 0, W, H))
        c.translate(BLEED, BLEED)  # origin = trim corner (bottom-left)

    def new_page(self):
        self.c.showPage()
        self.page_setup()

    def bg(self, key):
        self.c.setFillColor(cmyk(key))
        self.c.rect(-BLEED, -BLEED, self.w + 2 * BLEED, self.h + 2 * BLEED, stroke=0, fill=1)

    def save(self):
        self.c.save()

    # text --------------------------------------------------------
    def text(self, s, x, y, size, key, font="DMSans", tracking=0.0, anchor="start"):
        c = self.c
        cs = tracking * size
        w = pdfmetrics.stringWidth(s, font, size) + cs * (len(s) - 1)
        if anchor == "middle":
            x -= w / 2
        elif anchor == "end":
            x -= w
        to = c.beginText(x, y)
        to.setFont(font, size)
        to.setCharSpace(cs)
        to.setFillColor(cmyk(key))
        to.textOut(s)
        c.drawText(to)
        return w

    def line(self, x1, y1, x2, y2, key, width=0.35):
        self.c.setStrokeColor(cmyk(key))
        self.c.setLineWidth(width)
        self.c.line(x1, y1, x2, y2)

    # logo as outlines ---------------------------------------------
    def logo(self, variant, cx, top, width, key):
        runs, w, h, cap = B.logo_runs(variant)
        k = width / w
        ox = cx - width / 2
        c = self.c
        p = c.beginPath()
        for face, txt, size, x0, base, tr in runs:
            fs = size / face.upm
            items, _ = face.layout(txt, size, tr)
            for g, gx in items:
                pen = PDFPathPen(face.gs, p)
                tp = TransformPen(pen, (fs * k, 0, 0, fs * k, ox + (x0 + gx) * k, top - base * k))
                face.gs[g].draw(tp)
        c.setFillColor(cmyk(key))
        c.drawPath(p, stroke=0, fill=1, fillMode=0)
        return h * k


def visitenkarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-visitenkarte-85x55.pdf", 85, 55, "Visitenkarte Aurelia Beauty")
    W, H = d.w, d.h
    d.bg("beige")
    lw = 52 * mm
    _, w, h, _ = B.logo_runs("stacked")
    lh = h * lw / w
    d.logo("stacked", W / 2, H / 2 + lh / 2, lw, "tief")
    d.new_page()
    d.bg("creme")
    x = 7 * mm
    d.text("Natalija", x, H - 13 * mm, 15, "tief", "Italiana", 0.06)
    d.text("[FUNKTION]", x, H - 18.5 * mm, 5.6, "oliv", "DMSans-Medium", 0.2)
    lines = ["Mythen Center", "6438 Ibach SZ", PHONE, WEB, INSTA]
    y = 21 * mm
    for ln in lines:
        d.text(ln, x, y, 7, "text")
        y -= 3.6 * mm
    q = 17 * mm
    qx, qy = W - 7 * mm - q, 7 * mm
    d.c.setStrokeColor(cmyk("oliv"))
    d.c.setLineWidth(0.35)
    d.c.setDash(1.2, 1.2)
    d.c.rect(qx, qy, q, q, stroke=1, fill=0)
    d.c.setDash()
    d.text("QR", qx + q / 2, qy + q / 2 + 0.6 * mm, 6, "oliv", "DMSans-Medium", 0.2, "middle")
    d.text("BUCHUNG", qx + q / 2, qy + q / 2 - 2.6 * mm, 5, "oliv", "DMSans-Medium", 0.2, "middle")
    d.logo("monogram", W - 7 * mm - 3 * mm, H - 7 * mm, 6 * mm, "tief")
    d.save()


def gutschein():
    d = Doc(OUT["dir"] / "aurelia-beauty-gutschein-dl-210x99.pdf", 210, 99, "Gutschein Aurelia Beauty DL")
    W, H = d.w, d.h
    d.bg("creme")
    panel = 70 * mm
    d.c.setFillColor(cmyk("beige"))
    d.c.rect(W - panel, -BLEED, panel + BLEED, H + 2 * BLEED, stroke=0, fill=1)
    lw = 50 * mm
    _, w, h, _ = B.logo_runs("stacked")
    lh = h * lw / w
    d.logo("stacked", W - panel / 2, H / 2 + lh / 2, lw, "tief")
    x = 14 * mm
    d.text("Gutschein", x, H - 26 * mm, 34, "tief", "Italiana", 0.04)
    fields = ["FÜR", "VON", "BEHANDLUNG ODER WERT", "GÜLTIG BIS"]
    y = H - 44 * mm
    for f in fields:
        d.text(f, x, y + 1.6 * mm, 5.8, "oliv", "DMSans-Medium", 0.2)
        d.line(x + 38 * mm, y + 1.2 * mm, W - panel - 14 * mm, y + 1.2 * mm, "oliv", 0.4)
        y -= 11 * mm
    d.new_page()
    d.bg("tief")
    d.logo("horizontal", W / 2, H - 22 * mm, 80 * mm, "creme")
    d.text("NAILS · LASHES · BROWS · PMU", W / 2, H - 34 * mm, 6.5, "beige", "DMSans-Medium", 0.2, "middle")
    d.line(W / 2 - 10 * mm, H / 2 - 2 * mm, W / 2 + 10 * mm, H / 2 - 2 * mm, "oliv", 0.5)
    d.text("Einlösbar im Studio im Mythen Center, 6438 Ibach SZ.", W / 2, H / 2 - 12 * mm, 8, "creme", anchor="middle")
    d.text("Termin vereinbaren: " + PHONE, W / 2, H / 2 - 17 * mm, 8, "creme", anchor="middle")
    d.text("NR.", 14 * mm, 12 * mm, 6, "beige", "DMSans-Medium", 0.2)
    d.line(22 * mm, 11.6 * mm, 60 * mm, 11.6 * mm, "beige", 0.4)
    d.text(WEB, W - 14 * mm, 12 * mm, 7, "beige", anchor="end")
    d.save()


def terminkarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-terminkarte-85x55.pdf", 85, 55, "Terminkarte Aurelia Beauty")
    W, H = d.w, d.h
    d.bg("creme")
    lw = 58 * mm
    _, w, h, _ = B.logo_runs("horizontal")
    d.logo("horizontal", W / 2, H / 2 + 6 * mm, lw, "tief")
    d.text("NAILS · LASHES · BROWS · PMU", W / 2, H / 2 - 5 * mm, 5.6, "oliv", "DMSans-Medium", 0.2, "middle")
    d.new_page()
    d.bg("creme")
    x = 7 * mm
    d.text("Ihr nächster Termin", x, H - 12 * mm, 13, "tief", "Italiana", 0.04)
    y = H - 22 * mm
    for _ in range(3):
        d.text("DATUM", x, y, 5.2, "oliv", "DMSans-Medium", 0.2)
        d.line(x + 11 * mm, y - 0.4 * mm, x + 44 * mm, y - 0.4 * mm, "oliv", 0.35)
        d.text("ZEIT", x + 48 * mm, y, 5.2, "oliv", "DMSans-Medium", 0.2)
        d.line(x + 56 * mm, y - 0.4 * mm, W - 7 * mm, y - 0.4 * mm, "oliv", 0.35)
        y -= 8 * mm
    d.text("Verschieben oder absagen: " + PHONE, x, 6.5 * mm, 6.2, "text")
    d.save()


def dankeskarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-dankeskarte-a6.pdf", 105, 148, "Dankeskarte Aurelia Beauty A6")
    W, H = d.w, d.h
    d.bg("creme")
    d.c.setStrokeColor(cmyk("beige"))
    d.c.setLineWidth(0.6)
    d.c.rect(6 * mm, 6 * mm, W - 12 * mm, H - 12 * mm, stroke=1, fill=0)
    d.logo("monogram", W / 2, H - 30 * mm, 12 * mm, "tief")
    d.text("Danke", W / 2, H / 2 - 2 * mm, 44, "tief", "Italiana", 0.06, "middle")
    d.line(W / 2 - 8 * mm, H / 2 - 12 * mm, W / 2 + 8 * mm, H / 2 - 12 * mm, "oliv", 0.5)
    d.text("FÜR IHREN BESUCH", W / 2, H / 2 - 20 * mm, 6.5, "oliv", "DMSans-Medium", 0.2, "middle")
    d.new_page()
    d.bg("creme")
    y = H - 30 * mm
    for _ in range(7):
        d.line(14 * mm, y, W - 14 * mm, y, "beige", 0.5)
        y -= 10 * mm
    d.logo("horizontal", W / 2, 22 * mm, 52 * mm, "tief")
    d.text("MYTHEN CENTER · 6438 IBACH SZ", W / 2, 12 * mm, 5.6, "oliv", "DMSans-Medium", 0.2, "middle")
    d.save()


def sticker():
    d = Doc(OUT["dir"] / "aurelia-beauty-sticker-rund-50mm.pdf", 50, 50, "Sticker rund 50 mm Aurelia Beauty")
    W, H = d.w, d.h
    for bgk, fgk, sub in [("tief", "creme", "beige"), ("beige", "tief", "oliv")]:
        d.bg(bgk)
        d.logo("monogram", W / 2, H / 2 + 11 * mm, 15 * mm, fgk)
        d.text("AURELIA BEAUTY", W / 2, H / 2 - 7 * mm, 6.6, fgk, "Italiana", 0.2, "middle")
        d.text("IBACH SZ", W / 2, H / 2 - 12 * mm, 4.4, sub, "DMSans-Medium", 0.2, "middle")
        # cut contour as spot colour, overprinting (print file only)
        if not isinstance(COL["tief"], CMYKColor):
            if bgk == "tief":
                d.new_page()
            continue
        d.c.setStrokeColor(CUT)
        d.c.setStrokeOverprint(True)
        d.c.setLineWidth(0.25)
        d.c.circle(W / 2, H / 2, 25 * mm, stroke=1, fill=0)
        d.c.setStrokeOverprint(False)
        if bgk == "tief":
            d.new_page()
    d.save()


def previews(src):
    out = ASSETS / "vorlagen/vorschau"
    for pdf in sorted(src.glob("*.pdf")):
        doc = pdfium.PdfDocument(str(pdf))
        for i in range(len(doc)):
            page = doc[i]
            # crop to trim box: 3 mm on every side
            bleed_pt = BLEED
            img = page.render(scale=4, crop=(bleed_pt, bleed_pt, bleed_pt, bleed_pt)).to_pil().convert("RGB")
            img.thumbnail((900, 900))
            img.save(out / f"{pdf.stem}-{i + 1}.webp", "WEBP", quality=84)


def run_all():
    visitenkarte()
    gutschein()
    terminkarte()
    dankeskarte()
    sticker()


def build(colour_data):
    import tempfile
    from pathlib import Path
    from reportlab.lib.colors import Color
    # 1. print files in CMYK
    for e in colour_data:
        c, m, y, k = (v / 100 for v in e["cmyk"])
        COL[e["key"]] = CMYKColor(c, m, y, k)
    OUT["dir"] = ASSETS / "vorlagen/druck"
    run_all()
    # 2. screen previews from an sRGB twin, so the web preview shows the true brand colours
    for e in colour_data:
        r, g, b = (v / 255 for v in e["rgb"])
        COL[e["key"]] = Color(r, g, b)
    with tempfile.TemporaryDirectory() as tmp:
        OUT["dir"] = Path(tmp)
        run_all()
        previews(Path(tmp))
    OUT["dir"] = ASSETS / "vorlagen/druck"


if __name__ == "__main__":
    import json
    build(json.loads((ASSETS / "farben/aurelia-beauty-farben.json").read_text()))

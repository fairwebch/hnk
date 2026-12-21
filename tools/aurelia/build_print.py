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

# Contact data exactly as on the Brand Board (artifact "Aurelia Beauty Brand Board · Paleta 2")
NAME = "Natalija Rajkovic"
ADDR = ["Mythen Center Schwyz", "Mythencenterstrasse 18", "6438 Ibach"]
PHONE = "076 543 21 32"
WEB = "aureliabeauty.ch"
QR_SVG = B.HERE / "board/qr-termin.svg"  # from the board, points to aureliabeauty.ch/termin

# Print-only dark colour from the board (.bc.front, .gv.front, .px-dark)
NACHT_RGB = (0x2A, 0x2B, 0x22)
RGB = {}
MODE = {"cmyk": True, "xf": None}

ICONS = {
    "person": '<circle cx="12" cy="8" r="4"/><path d="M4 20.5c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
    "pin": '<path d="M12 21s-6.5-6-6.5-11a6.5 6.5 0 1 1 13 0c0 5-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    # the board shows an Instagram glyph next to the web address; a globe fits the content
    "web": '<circle cx="12" cy="12" r="8.5"/><ellipse cx="12" cy="12" rx="3.6" ry="8.5"/><path d="M3.5 12h17"/>',
}


def _rgb_to_col(rgb):
    from reportlab.lib.colors import Color
    if not MODE["cmyk"]:
        return Color(*(v / 255 for v in rgb))
    from PIL import Image, ImageCms
    if MODE["xf"] is None:
        prof = ImageCms.ImageCmsProfile(str(B.HERE / "default_cmyk.icc"))
        MODE["xf"] = ImageCms.buildTransform(ImageCms.createProfile("sRGB"), prof, "RGB", "CMYK",
                                             renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
    c = ImageCms.applyTransform(Image.new("RGB", (1, 1), tuple(rgb)), MODE["xf"]).getpixel((0, 0))
    return CMYKColor(*(round(v / 2.55) / 100 for v in c))


def cmyk(spec):
    """'key' or (fg, bg, alpha): a flat mix, so print needs no transparency."""
    if isinstance(spec, tuple):
        fg, bg, a = spec
        f, b = RGB[fg], RGB[bg]
        return _rgb_to_col([round(f[i] * a + b[i] * (1 - a)) for i in range(3)])
    return COL[spec]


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

    def Y(self, top_mm):
        """y from the top edge in mm -> PDF y."""
        return self.h - top_mm * mm

    def bg(self, key):
        self.c.setFillColor(cmyk(key))
        self.c.rect(-BLEED, -BLEED, self.w + 2 * BLEED, self.h + 2 * BLEED, stroke=0, fill=1)

    def save(self):
        self.c.save()

    # text --------------------------------------------------------
    def width(self, s, size, font="DMSans", tracking=0.0):
        return pdfmetrics.stringWidth(s, font, size) + tracking * size * (len(s) - 1)

    def text(self, s, x, y, size, key, font="DMSans", tracking=0.0, anchor="start"):
        c = self.c
        cs = tracking * size
        w = self.width(s, size, font, tracking)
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

    def logo_fs(self, variant, cx, cy, font_mm, key):
        """Logo at a CSS font size (mm), centred on (cx, cy). Returns its height."""
        _, w, h, _ = B.logo_runs(variant)
        k = font_mm * mm / 100
        self.logo(variant, cx, cy + h * k / 2, w * k, key)
        return h * k

    # icons and QR -------------------------------------------------
    def icon(self, name, x, top, size, key):
        from reportlab.graphics import renderPDF
        from reportlab.graphics.shapes import Group
        from svglib.svglib import svg2rlg
        import io
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
               f'stroke="#000" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')
        dr = svg2rlg(io.BytesIO(svg.encode()))
        col = cmyk(key)

        def paint(node):
            for ch in getattr(node, "contents", []):
                paint(ch)
            if hasattr(node, "strokeColor") and node.strokeColor is not None:
                node.strokeColor = col
            if hasattr(node, "fillColor"):
                node.fillColor = None
        paint(dr)
        k = size / 18  # svglib turns the 24 px viewBox into 18 pt
        dr.scale(k, k)
        dr.width, dr.height = size, size
        renderPDF.draw(dr, self.c, x, top - size)

    def qr(self, x, top, size, key, pad, frame=True):
        """QR from the board's SVG (horizontal runs of 1 module), framed like the board."""
        import re
        d = re.search(r' d="([^"]+)"', QR_SVG.read_text()).group(1)
        tokens = re.findall(r"[Mmh]|-?[\d.]+", d)
        cx = cy = 0.0
        runs = []
        i = 0
        while i < len(tokens):
            t = tokens[i]
            if t == "M":
                cx, cy = float(tokens[i + 1]), float(tokens[i + 2]); i += 3
            elif t == "m":
                cx += float(tokens[i + 1]); cy += float(tokens[i + 2]); i += 3
            elif t == "h":
                dx = float(tokens[i + 1]); runs.append((cx, cy - 0.5, dx)); cx += dx; i += 2
            else:
                i += 1
        n = 31  # viewBox 248 / scale 8
        c = self.c
        if frame:
            c.setStrokeColor(cmyk(key))
            c.setLineWidth(0.26 * mm)
            c.roundRect(x, top - size, size, size, pad * 0.85, stroke=1, fill=0)
        inner = size - 2 * pad
        u = inner / n
        c.setFillColor(cmyk(key))
        p = c.beginPath()
        for rx, ry, rw in runs:
            p.rect(x + pad + rx * u, top - pad - (ry + 1) * u, rw * u, u)
        c.drawPath(p, stroke=0, fill=1)


def visitenkarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-visitenkarte-85x55.pdf", 85, 55, "Visitenkarte Aurelia Beauty")
    W, H = d.w, d.h
    cq = 0.85  # 1cqw of an 85 mm card, the board is built in cqw
    # 1 front: dark, logo in beige
    d.bg("nacht")
    d.logo_fs("stacked", W / 2, H / 2, 12.5 * cq, "beige")
    d.new_page()
    # 2 back: beige, contacts with icons, QR to online booking
    d.bg("beige")
    fs = 3 * cq * mm
    pt = fs  # font size in pt units of the canvas
    lh = fs * 1.4
    items = [("person", [NAME]), ("pin", ADDR), ("phone", [PHONE]), ("web", [WEB])]
    tw = max(d.width(t, pt) for _, ls in items for t in ls)
    icon_col, icon_gap = 4 * cq * mm, 2.6 * cq * mm
    list_w = icon_col + icon_gap + tw
    qr_size, qr_pad = 28 * cq * mm, 1.4 * cq * mm
    gap, qr_lpad = 8 * cq * mm, 5 * cq * mm
    total = list_w + gap + qr_lpad + qr_size
    x0 = (W - total) / 2
    n_lines = sum(len(ls) for _, ls in items)
    list_h = n_lines * lh + (len(items) - 1) * 2.8 * cq * mm
    top = H / 2 + list_h / 2
    asc = (0.992 + (1.4 - 1.302) / 2) * fs
    for name, ls in items:
        d.icon(name, x0, top - 0.1 * fs, 4.2 * cq * mm, "text")
        for j, t in enumerate(ls):
            d.text(t, x0 + icon_col + icon_gap, top - asc - j * lh, pt, "text")
        top -= len(ls) * lh + 2.8 * cq * mm
    lx = x0 + list_w + gap
    d.line(lx, 0, lx, H, ("text", "beige", 0.22), 0.26 * mm)
    lab = 2.2 * cq * mm
    block = qr_size + 1.6 * cq * mm + lab * 1.2
    qtop = H / 2 + block / 2
    qx = lx + qr_lpad
    d.qr(qx, qtop, qr_size, "text", qr_pad)
    d.text("ONLINE TERMIN", qx + qr_size / 2, qtop - qr_size - 1.6 * cq * mm - lab * 0.95, lab,
           ("text", "beige", 0.85), "DMSans-Medium", 0.28, "middle")
    d.new_page()
    # 3 alternative front from the board: beige, logo in moss
    d.bg("beige")
    d.logo_fs("stacked", W / 2, H / 2, 12.5 * cq, "text")
    d.save()


def gutschein():
    d = Doc(OUT["dir"] / "aurelia-beauty-gutschein-dl-210x99.pdf", 210, 99, "Gutschein Aurelia Beauty DL")
    W, H = d.w, d.h
    cq = 2.1 * mm
    d.bg("nacht")
    d.logo_fs("stacked", W / 2, H / 2, 6.2 * 2.1, "beige")
    d.new_page()
    d.bg("beige")
    # vertical stack from the board CSS
    head = 6.4 * cq
    bw = 0.84 * W
    g = 1.1 * cq
    row = 7 * cq
    boxes_h = 2 * row + g
    qr = 8.5 * cq
    qlab = 0.95 * cq
    foot_h = 1.6 * cq + qr + 0.6 * cq + qlab * 1.6
    content = head + 2 * cq + boxes_h + 2 * cq + foot_h
    avail_top, avail_bot = 3 * cq, H - 5.4 * cq
    y = avail_top + ((avail_bot - avail_top) - content) / 2  # distance from top (pt)
    hb = y + (0.928 + (1 - 1.178) / 2) * head
    d.text("GUTSCHEIN", W / 2, H - hb, head, "text", "Italiana", 0.26, "middle")
    y += head + 2 * cq
    bx = (W - bw) / 2
    unit = (bw - 2 * g) / 3.2
    cols = [bx, bx + unit + g, bx + 2 * unit + 2 * g]
    cw = [unit, unit, 1.2 * unit]
    cells = [("Für:", 0, 0, 2), ("Betrag:", 0, 2, 1), ("Ort:", 1, 0, 1), ("Datum:", 1, 1, 1), ("Unterschrift:", 1, 2, 1)]
    lab = 2 * cq
    for t, r, c0, span in cells:
        x = cols[c0]
        w = sum(cw[c0:c0 + span]) + g * (span - 1)
        ty = y + r * (row + g)
        d.c.setFillColor(cmyk("creme"))
        d.c.roundRect(x, H - ty - row, w, row, 0.4 * cq, stroke=0, fill=1)
        d.text(t, x + 1.6 * cq, H - ty - 1.1 * cq - (0.928 + (1 - 1.178) / 2) * lab, lab, "text", "Italiana", 0.02)
    y += boxes_h + 2 * cq
    d.line(bx, H - y, bx + bw, H - y, ("text", "beige", 0.25), 0.26 * mm)
    y += 1.6 * cq
    # QR column right, info left, both centred on the row
    qblock = qr + 0.6 * cq + qlab * 1.6
    qx = bx + bw - qr - (qr * 0.0)
    lab_w = d.width("ONLINE TERMIN", qlab, "DMSans-Medium", 0.26)
    qcol_w = max(qr, lab_w)
    qx = bx + bw - qcol_w / 2 - qr / 2
    d.qr(qx, H - y, qr, "text", 0.5 * cq)
    d.text("ONLINE TERMIN", qx + qr / 2, H - y - qr - 0.6 * cq - qlab, qlab, ("text", "beige", 0.85), "DMSans-Medium", 0.26, "middle")
    fi = 1.25 * cq
    info = [f"{NAME} · {PHONE}", f"{ADDR[0]} · {ADDR[1]} · {ADDR[2]}", WEB]
    ih = len(info) * fi * 1.55
    iy = y + (qblock - ih) / 2
    for j, t in enumerate(info):
        d.text(t, bx, H - iy - (0.992 + (1.55 - 1.302) / 2) * fi - j * fi * 1.55, fi, "text", tracking=0.03)
    tf = 0.95 * cq
    d.text("Einlösbar für alle Behandlungen bei Aurelia Beauty. Keine Barauszahlung. Bei Verlust kein Ersatz.",
           W / 2, 1.6 * cq + 0.5 * tf, tf, ("text", "beige", 0.7), tracking=0.06, anchor="middle")
    d.save()


def _px_front(d, title, small, cq, title_cq=9, small_cq=2.4):
    W, H = d.w, d.h
    d.bg("nacht")
    tf, sf = title_cq * cq, small_cq * cq
    gap = 2.4 * cq
    tot = tf + gap + sf * 1.6
    top = H / 2 + tot / 2
    d.text(title, W / 2, top - (0.928 + (1 - 1.178) / 2) * tf, tf, "beige", "Italiana", 0.22, "middle")
    d.text(small, W / 2, top - tf - gap - (0.992 + (1.6 - 1.302) / 2) * sf, sf, ("beige", "nacht", 0.9),
           "DMSans-Medium", 0.3, "middle")


def terminkarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-terminkarte-85x55.pdf", 85, 55, "Terminkarte Aurelia Beauty")
    W, H = d.w, d.h
    cq = 0.85 * mm
    _px_front(d, "TERMIN", "AURELIA BEAUTY", cq)
    d.new_page()
    d.bg("beige")
    px, py = 7 * cq, 6 * cq
    row_h = 4.2 * cq
    foot = 2.1 * cq
    foot_h = foot * 1.5
    free = (H - 2 * py) - (3 * row_h + foot_h)
    step = row_h + free / 3
    lf = 2.2 * cq
    for i, lab in enumerate(["DATUM", "UHRZEIT", "BEHANDLUNG"]):
        base = py + row_h + i * step  # underline position from top
        w = d.text(lab, px, H - base + 0.6 * cq + 0.31 * lf, lf, "text", "DMSans-Medium", 0.22)
        d.line(px + w + 3 * cq, H - base, W - px, H - base, ("text", "beige", 0.75), 0.26 * mm)
    d.text(f"Bitte 24 Std. vorher absagen · {PHONE}", W / 2, py + 0.4 * foot, foot, ("text", "beige", 0.8),
           tracking=0.06, anchor="middle")
    d.save()


def treuekarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-treuekarte-85x55.pdf", 85, 55, "Treuekarte Aurelia Beauty")
    W, H = d.w, d.h
    cq = 0.85 * mm
    _px_front(d, "TREUE", "12 BEHANDLUNGEN · 20 % RABATT", cq)
    d.new_page()
    d.bg("beige")
    px, py = 6 * cq, 5 * cq
    r = 6 * cq
    gap = 2.6 * cq
    n_col = 6  # 12 Felder, das 12. mit 20 % Rabatt (Entscheid Dani, 21. 12. 2026)
    gap = 1.6 * cq
    r = min(r, ((W - 2 * px) - (n_col - 1) * gap) / n_col / 2)
    colw = ((W - 2 * px) - (n_col - 1) * gap) / n_col
    c = d.c
    for i in range(12):
        row, col = divmod(i, n_col)
        cx = px + col * (colw + gap) + colw / 2
        foot_top = py + 2.1 * cq * 1.6  # Oberkante Fusszeile
        grid_h = 2 * (2 * r) + gap
        top0 = H - ((H - foot_top) - grid_h) / 2 + 0.6 * cq  # Raster mittig über der Fusszeile
        cy = top0 - r - row * (2 * r + gap)
        if i == 11:
            c.setFillColor(cmyk("text"))
            c.circle(cx, cy, r, stroke=0, fill=1)
            gf = 3.6 * cq
            d.text("20 %", cx, cy - 0.35 * gf, gf, "beige", "Italiana", 0, "middle")
        else:
            c.setStrokeColor(cmyk(("text", "beige", 0.85)))
            c.setLineWidth(0.26 * mm)
            c.circle(cx, cy, r, stroke=1, fill=0)
            nf = 4.6 * cq
            d.text(str(i + 1), cx, cy - 0.35 * nf, nf, ("text", "beige", 0.85), "Italiana", 0, "middle")
    foot = 2.1 * cq
    d.text("Jede Behandlung ein Stempel · die 12. mit 20 % Rabatt", W / 2, py + 0.4 * foot, foot,
           ("text", "beige", 0.8), tracking=0.06, anchor="middle")
    d.save()


def dankeskarte():
    d = Doc(OUT["dir"] / "aurelia-beauty-dankeskarte-a6.pdf", 148, 105, "Dankeskarte Aurelia Beauty A6")
    W, H = d.w, d.h
    cq = 1.48 * mm
    _px_front(d, "DANKE", "SCHÖN, DASS DU DA WARST", cq, title_cq=11)
    d.new_page()
    d.bg("beige")
    from reportlab.lib.utils import simpleSplit
    bf = 2.3 * cq
    body = ("Danke für dein Vertrauen. Wenn dir die Behandlung gefallen hat, freuen wir uns über "
            "eine Google-Bewertung oder eine Empfehlung an deine Freundinnen.")
    lines = simpleSplit(body, "DMSans", bf, 0.7 * W)
    _, lw, lh, _ = B.logo_runs("stacked_plain")
    k = 7 * cq / 100
    logo_h = lh * k
    sf = 2.4 * cq
    gap = 2.4 * cq
    tail = 0.211 * 7 * cq  # rest of the BEAUTY line box below the baseline
    tot = logo_h + tail + gap + len(lines) * bf * 1.6 + gap + sf * 1.6
    top = H / 2 + tot / 2
    d.logo("stacked_plain", W / 2, top, lw * k, "text")
    y = top - logo_h - tail - gap
    for ln in lines:
        d.text(ln, W / 2, y - (0.992 + (1.6 - 1.302) / 2) * bf, bf, ("text", "beige", 0.9), anchor="middle")
        y -= bf * 1.6
    y -= gap
    d.text(WEB.upper(), W / 2, y - (0.992 + (1.6 - 1.302) / 2) * sf, sf, ("text", "beige", 0.9),
           "DMSans-Medium", 0.3, "middle")
    d.save()


def sticker():
    d = Doc(OUT["dir"] / "aurelia-beauty-sticker-rund-50mm.pdf", 50, 50, "Sticker rund 50 mm Aurelia Beauty")
    W, H = d.w, d.h
    cq = 0.5 * mm
    d.bg("nacht")
    c = d.c
    c.setStrokeColor(cmyk(("beige", "nacht", 0.45)))
    c.setLineWidth(0.26 * mm)
    c.circle(W / 2, H / 2, W / 2 * 0.88, stroke=1, fill=0)
    _, lw, lh, _ = B.logo_runs("stacked_plain")
    k = 12 * cq / 100
    sf = 3.4 * cq
    gap = 2 * cq
    F = 12 * cq
    below = 0.211 * F + gap + 1.141 * sf  # BEAUTY baseline -> IBACH baseline
    tot = lh * k + below
    top = H / 2 + tot / 2
    d.logo("stacked_plain", W / 2, top, lw * k, "beige")
    d.text("IBACH", W / 2, top - lh * k - below, sf, ("beige", "nacht", 0.9), "DMSans-Medium", 0.3, "middle")
    if MODE["cmyk"]:
        c.setStrokeColor(CUT)
        c.setStrokeOverprint(True)
        c.setLineWidth(0.25)
        c.circle(W / 2, H / 2, 25 * mm, stroke=1, fill=0)
        c.setStrokeOverprint(False)
    d.save()


def logo_pdfs():
    """Logo PDFs in CMYK (outlines, no bleed), same size and margin as the SVG files."""
    import build_assets as BA
    out = ASSETS / "logo/pdf"
    colours = {"dunkel": "tief", "beige": "beige", "creme": "creme"}
    for v, fname in BA.VARIANT_FILE.items():
        runs, w, h, cap = B.logo_runs(v)
        pad = cap * 0.25
        k = 0.75  # SVG px -> pt, the same physical size cairosvg would give
        W, H = (w + 2 * pad) * k, (h + 2 * pad) * k
        for cname, key in colours.items():
            c = canvas.Canvas(str(out / f"aurelia-beauty-{fname}-{cname}.pdf"), pagesize=(W, H))
            c.setTitle(f"Aurelia Beauty Logo {fname} {cname}")
            c.setAuthor("Aurelia Beauty")
            c.setSubject("Logo in Pfaden, CMYK, transparenter Hintergrund")
            path = c.beginPath()
            for face, txt, size, x0, base, tr in runs:
                fs = size / face.upm
                items, _ = face.layout(txt, size, tr)
                for gname, gx in items:
                    pen = PDFPathPen(face.gs, path)
                    tp = TransformPen(pen, (fs * k, 0, 0, fs * k, (pad + x0 + gx) * k, H - (pad + base) * k))
                    face.gs[gname].draw(tp)
            c.setFillColor(COL[key])
            c.drawPath(path, stroke=0, fill=1, fillMode=0)
            c.save()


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
    treuekarte()
    dankeskarte()
    sticker()


def build(colour_data):
    import tempfile
    from pathlib import Path
    from reportlab.lib.colors import Color
    for e in colour_data:
        RGB[e["key"]] = tuple(e["rgb"])
    RGB["nacht"] = NACHT_RGB
    # 1. print files in CMYK
    MODE["cmyk"] = True
    for e in colour_data:
        c, m, y, k = (v / 100 for v in e["cmyk"])
        COL[e["key"]] = CMYKColor(c, m, y, k)
    COL["nacht"] = _rgb_to_col(NACHT_RGB)
    OUT["dir"] = ASSETS / "vorlagen/druck"
    for old in OUT["dir"].glob("*.pdf"):
        old.unlink()
    run_all()
    logo_pdfs()
    # 2. screen previews from an sRGB twin, so the web preview shows the true brand colours
    MODE["cmyk"] = False
    for k2, rgb in RGB.items():
        COL[k2] = Color(*(v / 255 for v in rgb))
    for old in (ASSETS / "vorlagen/vorschau").glob("aurelia-beauty-*.webp"):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        OUT["dir"] = Path(tmp)
        run_all()
        previews(Path(tmp))
    OUT["dir"] = ASSETS / "vorlagen/druck"
    MODE["cmyk"] = True
    return COL["nacht"]


if __name__ == "__main__":
    import json
    data = json.loads((ASSETS / "farben/aurelia-beauty-farben.json").read_text())
    print(build(data["farben"] if isinstance(data, dict) and "farben" in data else data))

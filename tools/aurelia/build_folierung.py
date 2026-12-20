"""Folierung der Glasflächen, Entwurf 06.

Linien 1:1 wie das Bild «Eingang im Mythen Center», Farben aus Palette 2.
Oben links ausserhalb des grossen Bogens bleibt das Glas klar (keine Folie), sonst Milchglas,
unten links eine Fläche in Olivgrau, Bögen als Linie in Beige, Logo in Tiefe.
Grosses Schaufenster in zwei Varianten: A nur Logo, B Logo mit Leistungen.
Tür in zwei Varianten: Logo mit Öffnungszeiten, Online-Termin und QR-Code, oder dasselbe ohne QR-Code.

Erzeugt in tools/aurelia/folierung/:
  druckdaten/*-lesbar-aussen.pdf      1:1, CMYK + Sonderfarben Milchglas, Weiss, Linie-Beige, CutContour
  druckdaten/*-gespiegelt-innen.pdf   dasselbe gespiegelt, für Konterdruck und Montage innen
  druckdaten/*.svg                    1:1 in mm, RGB, Ebenen getrennt, zum Bearbeiten
  LIESMICH-DRUCKEREI.txt              alle Angaben für die Werbetechnik
  aurelia-beauty-folierung-ansicht.pdf  A3 quer, 3 Seiten, zur Abstimmung
  aurelia-beauty-folierung-entwurf-06.zip
"""
import json
import zipfile
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from reportlab.lib.colors import CMYKColor, CMYKColorSep, Color
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import brandlib as B
import build_print as P  # registers fonts, PDFPathPen

HERE = Path(__file__).parent
OUT = HERE / "folierung"
BLEED = 10  # mm Beschnitt rundum
INSET = 2  # mm Schneidekontur innerhalb des Glasmasses
DATE = "20.12.2026"
ENTWURF = "06"
DOMAIN = "aureliabeauty.ch"
QR_URL = "https://aureliabeauty.ch"

FARBEN = {e["key"]: e for e in json.loads((B.ASSETS / "farben/aurelia-beauty-farben.json").read_text())}

# Masse aus dem Bild «Eingang im Mythen Center» abgenommen (Glas ohne Rahmen, mm ab oberer linker Ecke).
# arc = grosser Bogen als Viertelellipse: Mitte (X, Y), Radius (X, Y). Klar bleibt, was oben links ausserhalb liegt.
# quarter = Fläche unten links, Viertelellipse um die untere linke Ecke, Radius (X, Y).
# logo = Breite der Buchstaben, lx = Mitte X, ltop = Oberkante AURELIA in Variante B (mit Leistungen).
GLAESER = [
    dict(key="01-glastuer", name="Glastür", w=790, h=1870, logo=526, lx=438, ltop=445, line=5,
         arc=(790, 689, 790, 598), quarter=(545, 657), varianten=("q", "o")),
    dict(key="02-grosses-schaufenster", name="Grosses Schaufenster", w=2290, h=1090, logo=1000, lx=1187, ltop=310,
         line=6, arc=(985, 669, 985, 669), quarter=(620, 416), varianten=("a", "b")),
    dict(key="03-kleines-schaufenster", name="Kleines Schaufenster", w=1035, h=725, logo=452, lx=536, ltop=206,
         line=4, arc=(445, 445, 445, 445), quarter=(280, 277), varianten=("a",)),
]
VARIANTE = {"a": ("a-nur-logo", "Variante A: nur Logo"), "b": ("b-logo-und-leistungen", "Variante B: Logo und Leistungen"),
            "q": ("mit-qr-code", "Tür mit QR-Code"), "o": ("ohne-qr-code", "Tür ohne QR-Code")}

RGB = {
    "klar": (0xDF, 0xE4, 0xE3),  # nur Darstellung von klarem Glas
    "milch": tuple(FARBEN["sand"]["rgb"]),  # nur Darstellung der Milchglasfolie
    "oliv": tuple(FARBEN["oliv"]["rgb"]),
    "linie": tuple(FARBEN["beige"]["rgb"]),
    "tief": tuple(FARBEN["tief"]["rgb"]),
}
_c = lambda key: [v / 100 for v in FARBEN[key]["cmyk"]]
CMYK_PRINT = {
    "milch": CMYKColorSep(*_c("sand"), spotName="Milchglas", density=1),
    "oliv": CMYKColor(*_c("oliv")),
    "linie": CMYKColorSep(*_c("beige"), spotName="Linie-Beige", density=1),
    "tief": CMYKColor(*_c("tief")),
    "weiss": CMYKColorSep(0.5, 0, 0, 0, spotName="Weiss", density=1),
    "cut": CMYKColorSep(0, 1, 0, 0, spotName="CutContour", density=1),
}


def col(name, cmyk_mode):
    return CMYK_PRINT[name] if cmyk_mode else Color(*(v / 255 for v in RGB[name]))


def logo_geom(g, tagline):
    """Logo-Läufe, Massstab k (mm pro Einheit) und Oberkante in mm.
    Variante A sitzt optisch auf derselben Mitte wie Variante B."""
    runs_b, w_b, h_b, _ = B.logo_runs("stacked")
    k = g["logo"] / w_b
    if tagline:
        return runs_b, k, g["ltop"], h_b * k
    runs_a, w_a, h_a, _ = B.logo_runs("stacked_plain")
    return runs_a, g["logo"] / w_a, g["ltop"] + (h_b - h_a) * k / 2, h_a * g["logo"] / w_a


def tagline_mm(g):
    _, w, _, _ = B.logo_runs("stacked")
    return round(12.0 / 493.5 * g["logo"], 1)  # Versalhöhe der Leistungen, am SVG gemessen


# Tür: Öffnungszeiten und Online-Termin unter dem Logo, Masse in mm ab Oberkante Glas.
INFO = dict(gap=70, label=18, label_track=0.2, value=44, pair_gap=50, plate=84, qr_gap=20, domain=24)


def qr_matrix(url=QR_URL):
    import qrcode
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(url)
    q.make(fit=True)
    return q.get_matrix()


def info_block(g, v):
    """Texte (face, text, grösse, x links, grundlinie ab oben, sperrung), weisse Platte und QR-Module."""
    if v not in ("q", "o"):
        return None
    I = INFO
    cx = g["lx"]
    _, _, ltop, lh = logo_geom(g, False)
    y = ltop + lh + I["gap"]
    texts = []

    def line(face, txt, size, track, top):
        _, w = face.layout(txt, size, track)
        base = top + face.cap / face.upm * size
        texts.append((face, txt, size, cx - w / 2, base, track))
        return base

    lab = lambda t, top: line(B.DMSANS_MED, t, I["label"], I["label_track"], top)
    val = lambda t, top: line(B.ITALIANA, t, I["value"], 0.0, top)
    y = lab("ÖFFNUNGSZEITEN", y) + 16
    y = val("Nach Vereinbarung", y) + I["pair_gap"]
    y = lab("TERMIN ONLINE BUCHEN", y) + 16
    plate, mods = None, []
    if v == "q":
        m = qr_matrix()
        n = len(m)
        mod = I["plate"] / (n + 8)  # 4 Module Ruhezone rundum
        px = cx - I["plate"] / 2
        plate = (px, y + 4, I["plate"])
        for r, row in enumerate(m):
            for c_, on in enumerate(row):
                if on:
                    mods.append((px + (c_ + 4) * mod, y + 4 + (r + 4) * mod, mod))
        y = y + 4 + I["plate"] + I["qr_gap"]
        line(B.DMSANS, DOMAIN, I["domain"], 0.02, y)
    else:
        val(DOMAIN, y)
    return dict(texts=texts, plate=plate, mods=mods)


def p_info_text(c, g, s, info):
    H = g["h"]
    path = c.beginPath()
    for face, txt, size, x0, base, tr in info["texts"]:
        fs = size / face.upm
        items, _ = face.layout(txt, size, tr)
        for gname, gx in items:
            pen = P.PDFPathPen(face.gs, path)
            face.gs[gname].draw(TransformPen(pen, (fs * s, 0, 0, fs * s, (x0 + gx) * s, (H - base) * s)))
    return path


def p_qr(c, g, s, info):
    H = g["h"]
    path = c.beginPath()
    for x, y, m in info["mods"]:
        path.rect(x * s, (H - y - m) * s, m * s, m * s)
    return path


# --- Zeichnen (PDF, Ursprung = untere linke Glasecke, s = pt pro mm) ------------------------------
def p_milch(c, g, s, b):
    W, H = g["w"], g["h"]
    ax, ay, rx, ry = g["arc"]
    p = c.beginPath()
    p.moveTo(-b * s, -b * s)
    p.lineTo((W + b) * s, -b * s)
    if ay - ry <= 0:
        p.lineTo((W + b) * s, (H + b) * s)
        p.lineTo(ax * s, (H + b) * s)
    else:
        p.lineTo((W + b) * s, (H - ay + ry) * s)
    p.arcTo((ax - rx) * s, (H - ay - ry) * s, (ax + rx) * s, (H - ay + ry) * s, 90, 90)
    p.lineTo(-b * s, (H - ay) * s)
    p.close()
    return p


def p_oliv(c, g, s, b):
    qx, qy = g["quarter"]
    p = c.beginPath()
    p.moveTo(-b * s, -b * s)
    p.lineTo(-b * s, qy * s)
    p.lineTo(0, qy * s)
    p.arcTo(-qx * s, -qy * s, qx * s, qy * s, 90, -90)
    p.lineTo(qx * s, -b * s)
    p.close()
    return p


def p_linien(c, g, s, grow=0.0):
    H = g["h"]
    qx, qy = g["quarter"]
    ax, ay, rx, ry = g["arc"]
    rx, ry = rx + grow, ry + grow
    p = c.beginPath()
    p.arc(-qx * s, -qy * s, qx * s, qy * s, 0, 90)
    p2 = c.beginPath()
    p2.arc((ax - rx) * s, (H - ay - ry) * s, (ax + rx) * s, (H - ay + ry) * s, 90, 90)
    return p, p2


def p_logo(c, g, s, tagline):
    runs, k, ltop, _ = logo_geom(g, tagline)
    ox = g["lx"] - g["logo"] / 2
    top = g["h"] - ltop
    path = c.beginPath()
    for face, txt, size, x0, base, tr in runs:
        fs = size / face.upm
        items, _ = face.layout(txt, size, tr)
        for gname, gx in items:
            pen = P.PDFPathPen(face.gs, path)
            tp = TransformPen(pen, (fs * k * s, 0, 0, fs * k * s, (ox + (x0 + gx) * k) * s, (top - base * k) * s))
            face.gs[gname].draw(tp)
    return path


def draw_glass(c, g, s, cmyk_mode, v, bleed=0.0, mirror=False):
    W, H = g["w"], g["h"]
    tagline = v == "b"
    info = info_block(g, v)
    lw = g["line"]
    c.saveState()
    if mirror:
        c.translate(W * s, 0)
        c.scale(-1, 1)
    clip = c.beginPath()
    clip.rect(-bleed * s, -bleed * s, (W + 2 * bleed) * s, (H + 2 * bleed) * s)
    c.clipPath(clip, stroke=0, fill=0)
    if not cmyk_mode:  # klares Glas nur in der Ansicht
        c.setFillColor(col("klar", False))
        c.rect(-bleed * s, -bleed * s, (W + 2 * bleed) * s, (H + 2 * bleed) * s, stroke=0, fill=1)
    # 1 Milchglas: Material, kein CMYK-Druck
    c.setFillColor(col("milch", cmyk_mode))
    c.drawPath(p_milch(c, g, s, bleed), stroke=0, fill=1)
    if cmyk_mode:
        # 2 Weiss als Unterdruck unter allem Farbigen, Überdrucken
        c.setFillOverprint(True)
        c.setStrokeOverprint(True)
        c.setFillColor(col("weiss", True))
        c.setStrokeColor(col("weiss", True))
        c.drawPath(p_oliv(c, g, s, bleed), stroke=0, fill=1)
        c.setLineWidth(lw * s)
        for p in p_linien(c, g, s):
            c.drawPath(p, stroke=1, fill=0)
        c.drawPath(p_logo(c, g, s, tagline), stroke=0, fill=1, fillMode=0)
        if info:
            c.drawPath(p_info_text(c, g, s, info), stroke=0, fill=1, fillMode=0)
            if info["plate"]:  # Weiss sichtbar als QR-Hintergrund
                px, py, ps = info["plate"]
                c.rect(px * s, (H - py - ps) * s, ps * s, ps * s, stroke=0, fill=1)
    # 3 Olivgrau
    c.setFillColor(col("oliv", cmyk_mode))
    c.drawPath(p_oliv(c, g, s, bleed), stroke=0, fill=1)
    # 4 Linien Beige
    c.setStrokeColor(col("linie", cmyk_mode))
    c.setLineWidth(lw * s)
    c.setLineCap(0)
    for p in p_linien(c, g, s):
        c.drawPath(p, stroke=1, fill=0)
    # 5 Logo Tiefe, Originalpfade
    c.setFillColor(col("tief", cmyk_mode))
    c.drawPath(p_logo(c, g, s, tagline), stroke=0, fill=1, fillMode=0)
    if info:
        c.drawPath(p_info_text(c, g, s, info), stroke=0, fill=1, fillMode=0)
        if info["plate"]:
            if not cmyk_mode:
                px, py, ps = info["plate"]
                c.setFillColor(Color(1, 1, 1))
                c.rect(px * s, (H - py - ps) * s, ps * s, ps * s, stroke=0, fill=1)
                c.setFillColor(col("tief", False))
            c.drawPath(p_qr(c, g, s, info), stroke=0, fill=1)
    if cmyk_mode:
        # 6 CutContour: Folienaussenkante 2 mm im Glas, Trennschnitt zum klaren Glas an der Aussenkante der Linie
        c.restoreState()
        c.saveState()
        if mirror:
            c.translate(W * s, 0)
            c.scale(-1, 1)
        c.setStrokeOverprint(True)
        c.setStrokeColor(col("cut", True))
        c.setLineWidth(0.25)
        c.rect(INSET * s, INSET * s, (W - 2 * INSET) * s, (H - 2 * INSET) * s, stroke=1, fill=0)
        c.drawPath(p_linien(c, g, s, grow=lw / 2)[1], stroke=1, fill=0)
    c.restoreState()


def fname(g, v, suffix):
    return f"aurelia-beauty-folie-{g['key']}-{VARIANTE[v][0]}{suffix}"


def production_pdf(g, v, mirror):
    suffix = "-gespiegelt-innen.pdf" if mirror else "-lesbar-aussen.pdf"
    path = OUT / "druckdaten" / fname(g, v, suffix)
    W, H = g["w"] * mm, g["h"] * mm
    b = BLEED * mm
    c = canvas.Canvas(str(path), pagesize=(W + 2 * b, H + 2 * b))
    c.setTitle(f"Aurelia Beauty Folierung {g['name']} {VARIANTE[v][1]} {g['w']} x {g['h']} mm")
    c.setAuthor("Aurelia Beauty")
    c.setSubject(f"1:1, Glasmass {g['w']} x {g['h']} mm = TrimBox, {BLEED} mm Beschnitt, "
                 f"{'gespiegelt fuer Konterdruck innen' if mirror else 'lesbar fuer Montage aussen'}")
    c.setBleedBox((0, 0, W + 2 * b, H + 2 * b))
    c.setTrimBox((b, b, b + W, b + H))
    c.translate(b, b)
    draw_glass(c, g, mm, True, v, bleed=BLEED, mirror=mirror)
    c.save()


def svg_file(g, v):
    W, H = g["w"], g["h"]
    runs, k, ltop, _ = logo_geom(g, v == "b")
    ox = g["lx"] - g["logo"] / 2
    pen = SVGPathPen(None)
    for face, txt, size, x0, base, tr in runs:
        fs = size / face.upm
        items, _ = face.layout(txt, size, tr)
        for gname, gx in items:
            tp = TransformPen(pen, (fs * k, 0, 0, -fs * k, ox + (x0 + gx) * k, ltop + base * k))
            face.gs[gname].draw(tp)
    hx = lambda n: "#%02X%02X%02X" % RGB[n]
    qx, qy = g["quarter"]
    ax, ay, rx, ry = g["arc"]
    lw = g["line"]
    top_y = ay - ry
    milch = f"M0 {ay} A{rx} {ry} 0 0 1 {ax} {top_y} H{W} V{H} H0 Z"
    crx, cry = rx + lw / 2, ry + lw / 2
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
<title>Aurelia Beauty Folierung {g["name"]}, {VARIANTE[v][1]}, {W} x {H} mm, lesbare Vorderansicht</title>
<defs><clipPath id="glas"><rect width="{W}" height="{H}"/></clipPath></defs>
<g clip-path="url(#glas)">
<!-- oben links ausserhalb des Bogens: klares Glas, keine Folie -->
<g id="ebene-1-milchglas"><path d="{milch}" fill="{hx("milch")}"/></g>
<g id="ebene-3-olivgrau"><path d="M0 {H - qy} A{qx} {qy} 0 0 1 {qx} {H} H0 Z" fill="{hx("oliv")}"/></g>
<g id="ebene-4-linien-beige" fill="none" stroke="{hx("linie")}" stroke-width="{lw}">
<path d="M0 {H - qy} A{qx} {qy} 0 0 1 {qx} {H}"/>
<path d="M{ax - rx} {ay} A{rx} {ry} 0 0 1 {ax} {ay - ry}"/>
</g>
<g id="ebene-5-logo"><path fill="{hx("tief")}" d="{pen.getCommands()}"/></g>
</g>
<g id="ebene-6-cutcontour" fill="none" stroke="#EC008C" stroke-width="0.3">
<rect x="{INSET}" y="{INSET}" width="{W - 2 * INSET}" height="{H - 2 * INSET}"/>
<path d="M{ax - crx} {ay} A{crx} {cry} 0 0 1 {ax} {ay - cry}"/>
</g>
</svg>
'''
    info = info_block(g, v)
    if info:
        txt = "".join(face.path(t, size, x0, base, tr)[0] for face, t, size, x0, base, tr in info["texts"])
        extra = f'<g id="ebene-5b-tuer-info"><path fill="{hx("tief")}" d="{txt}"/>'
        if info["plate"]:
            px, py, ps = info["plate"]
            qd = "".join(f"M{x:.3f} {y:.3f}h{m:.3f}v{m:.3f}h-{m:.3f}z" for x, y, m in info["mods"])
            extra += (f'<rect id="qr-weiss" x="{px:.2f}" y="{py:.2f}" width="{ps}" height="{ps}" fill="#FFFFFF"/>'
                      f'<path id="qr-code" fill="{hx("tief")}" d="{qd}"/>')
        extra += "</g>\n"
        svg = svg.replace("</g>\n<g id=\"ebene-6-cutcontour\"", extra + "</g>\n<g id=\"ebene-6-cutcontour\"")
    (OUT / "druckdaten" / fname(g, v, ".svg")).write_text(svg)


# --- Ansicht A3 --------------------------------------------------------------------
A3 = (420 * mm, 297 * mm)
INK = Color(*(v / 255 for v in RGB["tief"]))
MOOS = Color(*(v / 255 for v in FARBEN["text"]["rgb"]))
LINE = Color(*(v / 255 for v in FARBEN["beige"]["rgb"]))
PAPER = Color(*(v / 255 for v in (0xFB, 0xF9, 0xF5)))
M = 18 * mm
PAGES = 3


def text(c, s, x, y, size, font="DMSans", color=MOOS, anchor="start", track=0.0):
    w = P.pdfmetrics.stringWidth(s, font, size) + track * size * (len(s) - 1)
    if anchor == "end":
        x -= w
    elif anchor == "middle":
        x -= w / 2
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setCharSpace(track * size)
    t.setFillColor(color)
    t.textOut(s)
    c.drawText(t)


def label(c, s, x, y, anchor="start"):
    text(c, s.upper(), x, y, 7, "DMSans-Medium", INK, anchor, 0.18)


def frame(c, page, title, sub):
    W, H = A3
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    label(c, "Aurelia Beauty  /  Mythen Center Schwyz", M, H - 14 * mm)
    label(c, f"{DATE}  /  Entwurf {ENTWURF}", W - M, H - 14 * mm, "end")
    text(c, title, M, H - 28 * mm, 26, "Italiana", INK)
    text(c, sub, W - M, H - 28 * mm, 9, anchor="end")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(M, H - 34 * mm, W - M, H - 34 * mm)
    c.line(M, 16 * mm, W - M, 16 * mm)
    text(c, "Zur Abstimmung. Keine Produktionsfreigabe.", M, 10 * mm, 7.5, "DMSans-Medium", INK)
    text(c, f"0{page}  /  0{PAGES}", W - M, 10 * mm, 7.5, "DMSans-Medium", INK, "end")


def view_page(c, page, v):
    W, H = A3
    frame(c, page, "Folierung der Glasflächen",
          f"{VARIANTE[v][1]}  ·  Linien wie das Bild «Eingang im Mythen Center»  ·  Palette 2  ·  1:10")
    s = mm / 10
    gl = {g["key"][:2]: g for g in GLAESER}
    pos = {"02": (M, H - 52 * mm - 109 * mm), "03": (M, 26 * mm + 12 * mm), "01": (W - M - 79 * mm, H - 52 * mm - 187 * mm)}
    for k2, (x, y) in pos.items():
        g = gl[k2]
        vv = v if v in g["varianten"] else ({"a": "q", "b": "o"}[v] if k2 == "01" else "a")
        name = g["name"] + {"q": ", mit QR-Code", "o": ", ohne QR-Code"}.get(vv, "")
        label(c, f"{k2}  {name}", x, y + g["h"] * s + 4 * mm)
        text(c, f"{g['w']} × {g['h']} mm", x + g["w"] * s, y + g["h"] * s + 4 * mm, 7.5, anchor="end")
        c.saveState()
        c.translate(x, y)
        draw_glass(c, g, s, False, vv)
        c.restoreState()
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.rect(x, y, g["w"] * s, g["h"] * s, stroke=1, fill=0)
    lx, ly = M + 125 * mm, 26 * mm + 80 * mm
    label(c, "Material und Farben", lx, ly)
    text(c, VARIANTE[v][1].split(": ")[1][0].upper() + VARIANTE[v][1].split(": ")[1][1:], lx, ly - 11 * mm, 18, "Italiana", INK)
    rows = [("klar", "Oben links: klares Glas", "keine Folie"),
            ("milch", "Milchglasfolie, satiniert", "Material, Farbe hier nur zur Darstellung"),
            ("oliv", "Fläche unten links, Olivgrau #7F7F65", "CMYK 51 / 41 / 67 / 15, Weiss hinterlegt"),
            ("linie", "Bögen als Linie in Beige #DDCDB0", "CMYK 13 / 17 / 33 / 0, Weiss hinterlegt"),
            ("tief", "Logo in Tiefe #3A3A2E, Originalpfade", "CMYK 65 / 60 / 82 / 72, Weiss hinterlegt")]
    yy = ly - 22 * mm
    for key, a, b in rows:
        c.setFillColor(Color(*(x / 255 for x in RGB[key])))
        c.setStrokeColor(LINE)
        c.rect(lx, yy - 1.5 * mm, 9 * mm, 5.5 * mm, stroke=1, fill=1)
        text(c, a, lx + 13 * mm, yy + 1.5 * mm, 8.5, color=INK)
        text(c, b, lx + 13 * mm, yy - 2.2 * mm, 7.5)
        yy -= 11 * mm
    note = ("Das kleine Schaufenster bleibt in beiden Varianten nur mit Logo. Tür und Schaufenster frei kombinierbar." if v == "b"
            else "Tür und Schaufenster frei kombinierbar. QR-Code führt auf " + QR_URL + ".")
    text(c, note, W - M, 26 * mm, 7.5, anchor="end")
    c.showPage()


SPECS = [
    ("Verfahren", [
        "Empfohlen: Milchglasfolie (satiniert) digital bedrucken und konturschneiden.",
        "Der Milchglas-Effekt ist das Material, nicht gedruckt. Sonderfarbe «Milchglas»",
        "zeigt nur die Fläche der Folie und wird nicht in CMYK gedruckt.",
        "Alternative: klare Folie mit Weiss als Mattierung, dann «Milchglas» = Weiss reduziert."]),
    ("Ebenen und Sonderfarben", [
        "Milchglas: Folienfläche. Oben links ausserhalb des Bogens bleibt klares Glas.",
        "Weiss: Unterdruck unter Olivgrau, Linien und Logo, auf Überdrucken, damit",
        "die Farben auch bei Licht von innen deckend wirken.",
        "Linie-Beige: Bögen, CMYK 13 / 17 / 33 / 0. Olivgrau und Tiefe in CMYK.",
        "CutContour: Folienkante 2 mm innerhalb des Glases und Trennschnitt",
        "zum klaren Glas an der Aussenkante der Linie. 0.25 pt, Überdrucken."]),
    ("Dateien", [
        "1:1, TrimBox = Glasmass, 10 mm Beschnitt. Logo und Schrift in Pfaden.",
        f"Tür mit QR-Code: Code {INFO['plate']} mm inkl. Ruhezone auf Weiss deckend, nie spiegeln,",
        f"führt auf {QR_URL}. Vor dem Druck mit dem Handy testen.",
        "Je Datei «lesbar-aussen» und «gespiegelt-innen». SVG in mm zum Bearbeiten."]),
]
SPECS_R = [
    ("01  Montageseite", [
        "Empfohlen auf der Korridorseite (aussen), lesbare Dateien. So liegt",
        "der Druck vorne und die Farben sind am klarsten.",
        "Bei Montage innen: Konterdruck auf klarer Folie, gespiegelte Dateien,",
        "Weiss als letzte Schicht. Bedruckte Milchglasfolie innen wirkt von aussen matt."]),
    ("02  Rollenbreite und Nähte", [
        "Grosses Schaufenster quer verarbeiten: 1090 mm plus Beschnitt passt auf",
        "eine 1370er Rolle, so gibt es keine Naht durch das Logo.",
        "Tür und kleines Schaufenster passen ohne Naht."]),
    ("03  Vor Ort und Muster", [
        "Glas ohne Rahmen messen, Türgriff, Schloss und Beschläge aussparen.",
        "Muster in Originalgrösse bei Ladenlicht prüfen, erst nach Freigabe drucken.",
        "Beschriftung vorab mit der Verwaltung des Mythen Center abstimmen."]),
]


def specs_page(c):
    W, H = A3
    frame(c, PAGES, "Angaben zur Ausführung", "Für die Werbetechnik  ·  Masse in mm")
    label(c, "Format und Position", M, H - 46 * mm)
    text(c, "Bezugspunkt ist die obere linke Glasecke.", W - M, H - 46 * mm, 7.5, anchor="end")
    cols = [M, M + 70 * mm, M + 115 * mm, M + 150 * mm, M + 200 * mm, M + 230 * mm, M + 300 * mm]
    head = ["Glasfläche", "Breite × Höhe", "Logobreite", "Mitte X / Oberkante", "Linie", "Varianten", "Leistungen, Höhe"]
    y = H - 56 * mm
    for x, t in zip(cols, head):
        text(c, t, x, y, 8, "DMSans-Medium", INK)
    for g in GLAESER:
        c.setStrokeColor(LINE)
        c.line(M, y - 3 * mm, W - M, y - 3 * mm)
        y -= 9 * mm
        var = {("a", "b"): "A und B", ("q", "o"): "mit / ohne QR", ("a",): "nur A"}[tuple(g["varianten"])]
        tag = f"{tagline_mm(g)} mm (Variante B)" if "b" in g["varianten"] else "nicht vorgesehen"
        vals = [f"{g['key'][:2]}   {g['name']}", f"{g['w']} × {g['h']}", f"{g['logo']}", f"{g['lx']} / {g['ltop']}",
                f"{g['line']}", var, tag]
        for x, t in zip(cols, vals):
            text(c, t, x, y, 8.5, color=INK)
    c.line(M, y - 3 * mm, W - M, y - 3 * mm)
    text(c, "Oberkante = AURELIA in Variante B. In Variante A und an der Tür sitzt das Logo um die halbe Höhe der Leistungen tiefer.",
         M, y - 9 * mm, 7.5)
    for blocks, x in ((SPECS, M), (SPECS_R, M + 205 * mm)):
        yy = H - 112 * mm
        for title, lines in blocks:
            text(c, title, x, yy, 13, "Italiana", INK)
            yy -= 6.5 * mm
            for ln in lines:
                text(c, ln, x, yy, 8.5)
                yy -= 4.6 * mm
            yy -= 6 * mm
    c.showPage()


def ansicht():
    c = canvas.Canvas(str(OUT / "aurelia-beauty-folierung-ansicht.pdf"), pagesize=A3)
    c.setTitle(f"Aurelia Beauty Folierung der Glasflächen, Entwurf {ENTWURF}")
    c.setAuthor("Aurelia Beauty")
    view_page(c, 1, "a")
    view_page(c, 2, "b")
    specs_page(c)
    c.save()


def liesmich():
    lines = [f"AURELIA BEAUTY, FOLIERUNG DER GLASFLAECHEN, ENTWURF {ENTWURF}, {DATE}",
             "Mythen Center Schwyz, Mythencenterstrasse 18, 6438 Ibach",
             "Zur Abstimmung. Erst nach Masskontrolle und Freigabe des Musters produzieren.", ""]
    lines.append("GLASFLAECHEN (Glas ohne Rahmen, mm, Bezug obere linke Glasecke)")
    for g in GLAESER:
        var = {("a", "b"): "Varianten A (nur Logo) und B (Logo und Leistungen)",
               ("q", "o"): f"Logo, Oeffnungszeiten nach Vereinbarung, Online-Termin {DOMAIN}, mit oder ohne QR-Code",
               ("a",): "nur Variante A (nur Logo)"}[tuple(g["varianten"])]
        lines.append(f"  {g['key'][:2]} {g['name']}: {g['w']} x {g['h']}, Logobreite {g['logo']}, "
                     f"Linie {g['line']}, {var}")
    lines.append("")
    for title, ls in SPECS + SPECS_R:
        lines.append(title.upper().replace("  ", " "))
        lines.append("  " + " ".join(ls))
        lines.append("")
    lines += ["DATEIEN IN druckdaten/",
              "  <glas>-<variante>-lesbar-aussen.pdf     Montage aussen, ungespiegelt",
              "  <glas>-<variante>-gespiegelt-innen.pdf  Konterdruck, Montage innen",
              "  <glas>-<variante>.svg                   bearbeitbar, RGB, Ebenen getrennt", "",
              "FARBEN (Palette 2 des Brand Portals)",
              "  Olivgrau  #7F7F65  CMYK 51 / 41 / 67 / 15",
              "  Beige     #DDCDB0  CMYK 13 / 17 / 33 / 0",
              "  Tiefe     #3A3A2E  CMYK 65 / 60 / 82 / 72", "",
              "KONTAKT",
              "  Natalija Rajkovic, Aurelia Beauty, 076 543 21 32"]
    (OUT / "LIESMICH-DRUCKEREI.txt").write_text("\n".join(lines) + "\n")


def previews():
    import pypdfium2 as pdfium
    (OUT / "vorschau").mkdir(parents=True, exist_ok=True)
    for old in (OUT / "vorschau").glob("*.png"):
        old.unlink()
    doc = pdfium.PdfDocument(str(OUT / "aurelia-beauty-folierung-ansicht.pdf"))
    for i in range(len(doc)):
        doc[i].render(scale=2.5).to_pil().convert("RGB").save(OUT / "vorschau" / f"ansicht-seite-{i + 1}.png")


def main():
    (OUT / "druckdaten").mkdir(parents=True, exist_ok=True)
    for old in list((OUT / "druckdaten").glob("*")) + list(OUT.glob("*.zip")):
        old.unlink()
    for g in GLAESER:
        for v in g["varianten"]:
            production_pdf(g, v, False)
            production_pdf(g, v, True)
            svg_file(g, v)
    ansicht()
    liesmich()
    previews()
    with zipfile.ZipFile(OUT / f"aurelia-beauty-folierung-entwurf-{ENTWURF}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("LIESMICH-DRUCKEREI.txt", "aurelia-beauty-folierung-ansicht.pdf"):
            z.write(OUT / f, f)
        for f in sorted((OUT / "druckdaten").glob("*")):
            z.write(f, f"druckdaten/{f.name}")
    print("ok")




# --- Brand Portal -------------------------------------------------------------------
PORTAL_DIR = B.ASSETS / "folierung"
PORTAL_ZIP = "aurelia-beauty-folierung-druckdaten.zip"
PORTAL_PDF = "aurelia-beauty-folierung-ansicht.pdf"
PX_PER_MM = 0.5


def portal_previews():
    """WebP je Glas und Variante für die Sektion «Schaufenster», alle im selben Massstab."""
    import io
    import pypdfium2 as pdfium
    out = PORTAL_DIR / "vorschau"
    out.mkdir(parents=True, exist_ok=True)
    s = mm / 10
    sizes = {}
    for g in GLAESER:
        for v in g["varianten"]:
            vv = v
            buf = io.BytesIO()
            c = canvas.Canvas(buf, pagesize=(g["w"] * s, g["h"] * s))
            draw_glass(c, g, s, False, vv)
            c.save()
            page = pdfium.PdfDocument(buf.getvalue())[0]
            img = page.render(scale=PX_PER_MM * 10 / (72 / 25.4)).to_pil().convert("RGB")
            name = f"{g['key']}-{VARIANTE[v][0]}.webp"
            img.save(out / name, "WEBP", quality=86)
            sizes[name] = img.size
    return sizes


def to_portal():
    """Kopiert Ansicht und Druckdaten ins Portal und erzeugt die Vorschaubilder."""
    import shutil
    main()
    if PORTAL_DIR.exists():
        shutil.rmtree(PORTAL_DIR)
    PORTAL_DIR.mkdir(parents=True)
    shutil.copy(OUT / "aurelia-beauty-folierung-ansicht.pdf", PORTAL_DIR / PORTAL_PDF)
    shutil.copy(OUT / f"aurelia-beauty-folierung-entwurf-{ENTWURF}.zip", PORTAL_DIR / PORTAL_ZIP)
    return portal_previews()


if __name__ == "__main__":
    import sys
    to_portal() if "--portal" in sys.argv else main()
    print("portal" if "--portal" in sys.argv else "")

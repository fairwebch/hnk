"""Folierung der Glasflächen, Entwurf 04: Linien 1:1 wie das Bild «Eingang im Mythen Center», Farben aus Palette 2.

Oben links ausserhalb des grossen Bogens bleibt das Glas klar (keine Folie), innerhalb Satinfolie,
unten links eine Fläche in Olivgrau. Bögen als Linie in Beige, Logo in Tiefe.

Erzeugt in tools/aurelia/folierung/:
  druckdaten/<glas>-lesbar-aussen.pdf     1:1, CMYK + 2 Sonderfarben, 10 mm Beschnitt
  druckdaten/<glas>-gespiegelt-innen.pdf  dasselbe gespiegelt, für Montage innen
  druckdaten/<glas>.svg                   1:1 in mm, RGB, bearbeitbar
  aurelia-beauty-folierung-ansicht.pdf    A3 quer, 2 Seiten, zur Abstimmung
  vorschau/<glas>.png                     Bildschirmvorschau
"""
import io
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
BLEED = 10  # mm
DATE = "20.12.2026"

FARBEN = {e["key"]: e for e in json.loads((B.ASSETS / "farben/aurelia-beauty-farben.json").read_text())}

# Masse aus dem Bild «Eingang im Mythen Center» abgenommen (Glas ohne Rahmen, mm ab oberer linker Ecke).
# arc = grosser Bogen als Viertelellipse: Mitte (X, Y), Radius (X, Y). Klar bleibt, was oben links ausserhalb liegt.
# quarter = Fläche unten links, Viertelellipse um die untere linke Ecke, Radius (X, Y).
# logo = Breite der Buchstaben, lx = Mitte X, ltop = Oberkante AURELIA.
GLAESER = [
    dict(key="01-glastuer", name="Glastür", w=790, h=1870, logo=526, lx=438, ltop=445, gold=5,
         arc=(790, 689, 790, 598), quarter=(545, 657), tagline=False),
    dict(key="02-grosses-schaufenster", name="Grosses Schaufenster", w=2290, h=1090, logo=1000, lx=1187, ltop=310,
         gold=6, arc=(985, 669, 985, 669), quarter=(620, 416), tagline=True),
    dict(key="03-kleines-schaufenster", name="Kleines Schaufenster", w=1035, h=725, logo=452, lx=536, ltop=206,
         gold=4, arc=(445, 445, 445, 445), quarter=(280, 277), tagline=False),
]

RGB = {
    "klar": (0xDF, 0xE4, 0xE3),  # nur Darstellung von klarem Glas
    "satin": tuple(FARBEN["sand"]["rgb"]),  # nur Darstellung der Satinfolie
    "creme": tuple(FARBEN["oliv"]["rgb"]),  # Fläche unten links: Olivgrau
    "gold": tuple(FARBEN["beige"]["rgb"]),  # Linien: Beige
    "tief": tuple(FARBEN["tief"]["rgb"]),
}
_c = lambda key: [v / 100 for v in FARBEN[key]["cmyk"]]
CMYK_PRINT = {
    "satin": CMYKColorSep(*_c("sand"), spotName="Satinfolie", density=1),
    "creme": CMYKColor(*_c("oliv")),
    "gold": CMYKColorSep(*_c("beige"), spotName="Linie-Beige", density=1),
    "tief": CMYKColor(*_c("tief")),
}


def col(name, cmyk_mode):
    return CMYK_PRINT[name] if cmyk_mode else Color(*(v / 255 for v in RGB[name]))


def logo_geom(g):
    variant = "stacked" if g["tagline"] else "stacked_plain"
    runs, w, h, cap = B.logo_runs(variant)
    k = g["logo"] / w
    return variant, runs, w, h, k


def draw_glass(c, g, s, cmyk_mode, bleed=0.0, mirror=False):
    """Zeichnet ein Glas. Ursprung = untere linke Glasecke, s = pt pro mm."""
    W, H = g["w"], g["h"]
    c.saveState()
    if mirror:
        c.translate(W * s, 0)
        c.scale(-1, 1)
    clip = c.beginPath()
    clip.rect(-bleed * s, -bleed * s, (W + 2 * bleed) * s, (H + 2 * bleed) * s)
    c.clipPath(clip, stroke=0, fill=0)
    ax, ay, rx, ry = g["arc"]
    b = bleed
    if not cmyk_mode:  # klares Glas nur in der Ansicht zeigen
        c.setFillColor(col("klar", False))
        c.rect(-b * s, -b * s, (W + 2 * b) * s, (H + 2 * b) * s, stroke=0, fill=1)
    # Ebene 1: Satinfolie, alles ausser oben links ausserhalb des Bogens
    p = c.beginPath()
    p.moveTo(-b * s, -b * s)
    p.lineTo((W + b) * s, -b * s)
    apex = H - (ay - ry)
    if ay - ry <= 0:
        p.lineTo((W + b) * s, (H + b) * s)
        p.lineTo(ax * s, (H + b) * s)
    else:
        p.lineTo((W + b) * s, apex * s)
    p.arcTo((ax - rx) * s, (H - ay - ry) * s, (ax + rx) * s, (H - ay + ry) * s, 90, 90)
    p.lineTo(-b * s, (H - ay) * s)
    p.close()
    c.setFillColor(col("satin", cmyk_mode))
    c.drawPath(p, stroke=0, fill=1)
    # Ebene 2: Fläche unten links in Olivgrau
    qx, qy = g["quarter"]
    p = c.beginPath()
    p.moveTo(-bleed * s, -bleed * s)
    p.lineTo(-bleed * s, qy * s)
    p.lineTo(0, qy * s)
    p.arcTo(-qx * s, -qy * s, qx * s, qy * s, 90, -90)
    p.lineTo(qx * s, -bleed * s)
    p.close()
    c.setFillColor(col("creme", cmyk_mode))
    c.drawPath(p, stroke=0, fill=1)
    # Ebene 3: Linien in Beige
    c.setStrokeColor(col("gold", cmyk_mode))
    c.setLineWidth(g["gold"] * s)
    c.setLineCap(0)
    p = c.beginPath()
    p.arc(-qx * s, -qy * s, qx * s, qy * s, 0, 90)
    c.drawPath(p, stroke=1, fill=0)
    cx, cy = ax, H - ay
    p = c.beginPath()
    p.arc((cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s, 90, 90)
    c.drawPath(p, stroke=1, fill=0)
    # Ebene 4: Logo in Tiefe, Originalpfade
    variant, runs, w, h, k = logo_geom(g)
    ox = g["lx"] - g["logo"] / 2
    top = H - g["ltop"]
    path = c.beginPath()
    for face, txt, size, x0, base, tr in runs:
        fs = size / face.upm
        items, _ = face.layout(txt, size, tr)
        for gname, gx in items:
            pen = P.PDFPathPen(face.gs, path)
            tp = TransformPen(pen, (fs * k * s, 0, 0, fs * k * s, (ox + (x0 + gx) * k) * s, (top - base * k) * s))
            face.gs[gname].draw(tp)
    c.setFillColor(col("tief", cmyk_mode))
    c.drawPath(path, stroke=0, fill=1, fillMode=0)
    c.restoreState()
    return h * k


def production_pdf(g, mirror):
    suffix = "gespiegelt-innen" if mirror else "lesbar-aussen"
    path = OUT / "druckdaten" / f"aurelia-beauty-folie-{g['key']}-{suffix}.pdf"
    W, H = g["w"] * mm, g["h"] * mm
    b = BLEED * mm
    c = canvas.Canvas(str(path), pagesize=(W + 2 * b, H + 2 * b))
    c.setTitle(f"Aurelia Beauty Folierung {g['name']} {g['w']} x {g['h']} mm")
    c.setAuthor("Aurelia Beauty")
    c.setSubject(f"1:1, Glasmass {g['w']} x {g['h']} mm, {BLEED} mm Beschnitt, "
                 f"{'gespiegelt fuer Montage innen' if mirror else 'lesbar fuer Montage aussen'}")
    c.setBleedBox((0, 0, W + 2 * b, H + 2 * b))
    c.setTrimBox((b, b, b + W, b + H))
    c.translate(b, b)
    draw_glass(c, g, mm, True, bleed=BLEED, mirror=mirror)
    c.save()
    return path


def svg_file(g):
    W, H = g["w"], g["h"]
    variant, runs, w, h, k = logo_geom(g)
    ox = g["lx"] - g["logo"] / 2
    top = g["ltop"]
    pen = SVGPathPen(None)
    for face, txt, size, x0, base, tr in runs:
        fs = size / face.upm
        items, _ = face.layout(txt, size, tr)
        for gname, gx in items:
            tp = TransformPen(pen, (fs * k, 0, 0, -fs * k, ox + (x0 + gx) * k, top + base * k))
            face.gs[gname].draw(tp)
    hx = lambda n: "#%02X%02X%02X" % RGB[n]
    qx, qy = g["quarter"]
    ax, ay, rx, ry = g["arc"]
    top_y = ay - ry
    satin = (f"M0 {ay} A{rx} {ry} 0 0 1 {ax} {top_y} " + (f"H{W} " if top_y > 0 else f"H{W} ") + f"V{H} H0 Z")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
<title>Aurelia Beauty Folierung {g["name"]} {W} x {H} mm, lesbare Vorderansicht</title>
<defs><clipPath id="glas"><rect width="{W}" height="{H}"/></clipPath></defs>
<g clip-path="url(#glas)">
<!-- oben links ausserhalb des Bogens: klares Glas, keine Folie -->
<g id="ebene-1-satinfolie"><path d="{satin}" fill="{hx("satin")}"/></g>
<g id="ebene-2-olivgrau"><path d="M0 {H - qy} A{qx} {qy} 0 0 1 {qx} {H} H0 Z" fill="{hx("creme")}"/></g>
<g id="ebene-3-linien-beige" fill="none" stroke="{hx("gold")}" stroke-width="{g["gold"]}">
<path d="M0 {H - qy} A{qx} {qy} 0 0 1 {qx} {H}"/>
<path d="M{ax - rx} {ay} A{rx} {ry} 0 0 1 {ax} {ay - ry}"/>
</g>
<g id="ebene-4-logo"><path fill="{hx("tief")}" d="{pen.getCommands()}"/></g>
</g>
</svg>
'''
    (OUT / "druckdaten" / f"aurelia-beauty-folie-{g['key']}.svg").write_text(svg)


# --- Ansicht A3 --------------------------------------------------------------------
A3 = (420 * mm, 297 * mm)
INK = Color(*(v / 255 for v in RGB["tief"]))
MOOS = Color(*(v / 255 for v in FARBEN["text"]["rgb"]))
LINE = Color(*(v / 255 for v in FARBEN["beige"]["rgb"]))
PAPER = Color(*(v / 255 for v in (0xFB, 0xF9, 0xF5)))
M = 18 * mm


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


def frame(c, page):
    W, H = A3
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    label(c, "Aurelia Beauty  /  Mythen Center Schwyz", M, H - 14 * mm)
    label(c, f"{DATE}  /  Entwurf 04", W - M, H - 14 * mm, "end")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(M, H - 34 * mm, W - M, H - 34 * mm)
    c.line(M, 16 * mm, W - M, 16 * mm)
    text(c, "Zur Abstimmung. Keine Produktionsfreigabe.", M, 10 * mm, 7.5, "DMSans-Medium", INK)
    text(c, f"0{page}  /  02", W - M, 10 * mm, 7.5, "DMSans-Medium", INK, "end")


def ansicht():
    W, H = A3
    path = OUT / "aurelia-beauty-folierung-ansicht.pdf"
    c = canvas.Canvas(str(path), pagesize=A3)
    c.setTitle("Aurelia Beauty Folierung der Glasflächen, Entwurf 04")
    c.setAuthor("Aurelia Beauty")
    # Seite 1
    frame(c, 1)
    text(c, "Folierung der Glasflächen", M, H - 28 * mm, 26, "Italiana", INK)
    text(c, "Linien wie das Bild «Eingang im Mythen Center»  ·  Farben Palette 2  ·  Massstab 1:10", W - M, H - 28 * mm, 9, anchor="end")
    s = mm / 10
    gl = {g["key"][:2]: g for g in GLAESER}
    pos = {"02": (M, H - 52 * mm - 109 * mm), "03": (M, 26 * mm + 12 * mm), "01": (W - M - 79 * mm, H - 52 * mm - 187 * mm)}
    for k2, (x, y) in pos.items():
        g = gl[k2]
        label(c, f"{k2}  {g['name']}", x, y + g["h"] * s + 4 * mm)
        text(c, f"{g['w']} × {g['h']} mm", x + g["w"] * s, y + g["h"] * s + 4 * mm, 7.5, anchor="end")
        c.saveState()
        c.translate(x, y)
        draw_glass(c, g, s, False)
        c.restoreState()
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.rect(x, y, g["w"] * s, g["h"] * s, stroke=1, fill=0)
    # Legende
    lx, ly = M + 125 * mm, 26 * mm + 80 * mm
    label(c, "Material und Farben", lx, ly)
    text(c, "Palette 2", lx, ly - 11 * mm, 18, "Italiana", INK)
    rows = [("klar", "Oben links: klares Glas", "keine Folie"),
            ("satin", "Satinierte Sichtschutzfolie", "Material, Farbe hier nur zur Darstellung"),
            ("creme", "Fläche unten links, Olivgrau #7F7F65", "CMYK 51 / 41 / 67 / 15"),
            ("gold", "Bögen als Linie in Beige #DDCDB0", "CMYK 13 / 17 / 33 / 0"),
            ("tief", "Logo in Tiefe #3A3A2E, Originalpfade", "CMYK 65 / 60 / 82 / 72")]
    yy = ly - 22 * mm
    for key, a, b in rows:
        c.setFillColor(Color(*(v / 255 for v in RGB[key])))
        c.setStrokeColor(LINE)
        c.rect(lx, yy - 1.5 * mm, 9 * mm, 5.5 * mm, stroke=1, fill=1)
        text(c, a, lx + 13 * mm, yy + 1.5 * mm, 8.5, color=INK)
        text(c, b, lx + 13 * mm, yy - 2.2 * mm, 7.5)
        yy -= 11 * mm
    text(c, "Einzelansichten ohne Rahmen, die Anordnung zeigt keine Montageposition.", W - M, 26 * mm, 7.5, anchor="end")
    c.showPage()
    # Seite 2
    frame(c, 2)
    text(c, "Angaben zur Ausführung", M, H - 28 * mm, 26, "Italiana", INK)
    text(c, "Für die Werbetechnik  ·  Masse in mm", W - M, H - 28 * mm, 9, anchor="end")
    label(c, "Format und Position", M, H - 46 * mm)
    text(c, "Bezugspunkt für die Logomitte ist die obere linke Glasecke.", W - M, H - 46 * mm, 7.5, anchor="end")
    cols = [M, M + 80 * mm, M + 135 * mm, M + 175 * mm, M + 220 * mm, M + 255 * mm, M + 300 * mm]
    head = ["Glasfläche", "Breite × Höhe", "Logobreite", "Mitte X / Oberkante", "Linie", "Tagline", "Anzahl"]
    y = H - 56 * mm
    for x, t in zip(cols, head):
        text(c, t, x, y, 8, "DMSans-Medium", INK)
    for g in GLAESER:
        c.setStrokeColor(LINE)
        c.line(M, y - 3 * mm, W - M, y - 3 * mm)
        y -= 9 * mm
        vals = [f"{g['key'][:2]}   {g['name']}", f"{g['w']} × {g['h']}", f"{g['logo']}", f"{g['lx']} / {g['ltop']}",
                f"{g['gold']}", "ja" if g["tagline"] else "nein, zu fein", "1"]
        for x, t in zip(cols, vals):
            text(c, t, x, y, 8.5, color=INK)
    c.line(M, y - 3 * mm, W - M, y - 3 * mm)

    blocks_l = [
        ("Daten", ["Pro Glas ein PDF in CMYK mit 10 mm Beschnitt, Seitengrösse = Glasmass plus Beschnitt,",
                   "TrimBox = Glasmass. Je eine Version lesbar (Montage aussen) und gespiegelt",
                   "(Montage innen). Dazu ein SVG in mm zum Bearbeiten, Ebenen getrennt."]),
        ("Ebenen und Farben", ["1 Satinfolie, Sonderfarbe «Satinfolie», Farbe nur zur Darstellung.",
                               "Oben links ausserhalb des grossen Bogens bleibt das Glas klar.",
                               "2 Fläche unten links, Olivgrau CMYK 51 / 41 / 67 / 15, deckend.",
                               "3 Bögen, Sonderfarbe «Linie-Beige», CMYK 13 / 17 / 33 / 0, separat plotten.",
                               "4 Logo, Tiefe CMYK 65 / 60 / 82 / 72, Originalpfade, keine Schrift."]),
        ("Logo", ["Am besten als Plotterfolie in Tiefe auf die Satinfolie, so bleiben die feinen Striche",
                  "sauber. Tagline NAILS · LASHES · BROWS · PMU nur auf dem grossen Schaufenster,",
                  "dort ist sie 24 mm hoch. Auf Tür und kleinem Fenster wäre sie 11 bis 13 mm und zu fein."]),
    ]
    blocks_r = [
        ("01  Glas und Beschläge ausmessen", ["Sichtbare Glasbreite und -höhe ohne Rahmen vor Ort prüfen.",
                                              "Türgriff, Schloss und Beschläge aufnehmen, die Zeichnung hat",
                                              "keine Aussparungen."]),
        ("02  Montageseite festlegen", ["Satinfolie wird meist innen montiert, dann die gespiegelten",
                                       "Dateien verwenden. Bei Montage aussen die lesbaren Dateien.",
                                       "Folie 2 mm kleiner als das Glas oder Beschnitt nach Absprache."]),
        ("03  Muster vor Produktion", ["Satinfolie, Olivgrau, Linie und Logo als Muster in Originalgrösse vor Ort",
                                      "bei Ladenlicht prüfen. Erst nach Freigabe produzieren."]),
    ]
    for blocks, x in ((blocks_l, M), (blocks_r, M + 205 * mm)):
        yy = H - 112 * mm
        for title, lines in blocks:
            text(c, title, x, yy, 13, "Italiana", INK)
            yy -= 6.5 * mm
            for ln in lines:
                text(c, ln, x, yy, 8.5)
                yy -= 4.6 * mm
            yy -= 7 * mm
    c.save()
    return path


def previews():
    import pypdfium2 as pdfium
    (OUT / "vorschau").mkdir(parents=True, exist_ok=True)
    doc = pdfium.PdfDocument(str(OUT / "aurelia-beauty-folierung-ansicht.pdf"))
    for i in range(len(doc)):
        doc[i].render(scale=2.5).to_pil().convert("RGB").save(OUT / "vorschau" / f"ansicht-seite-{i + 1}.png")


def main():
    (OUT / "druckdaten").mkdir(parents=True, exist_ok=True)
    for old in (OUT / "druckdaten").glob("*"):
        old.unlink()
    for g in GLAESER:
        production_pdf(g, False)
        production_pdf(g, True)
        svg_file(g)
    ansicht()
    previews()
    with zipfile.ZipFile(OUT / "aurelia-beauty-folierung-entwurf-04.zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(OUT / "aurelia-beauty-folierung-ansicht.pdf", "aurelia-beauty-folierung-ansicht.pdf")
        for f in sorted((OUT / "druckdaten").glob("*")):
            z.write(f, f"druckdaten/{f.name}")
    print("ok")


if __name__ == "__main__":
    main()

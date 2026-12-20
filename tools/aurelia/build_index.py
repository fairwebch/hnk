"""Writes assets/manifest.json, the «Alles herunterladen» zip and the offline data file."""
import json
import zipfile

from brandlib import ASSETS, PORTAL

ZIP_NAME = "aurelia-beauty-brand-assets.zip"
PRINT_ZIP = "aurelia-beauty-druckpaket.zip"
SKIP_DIRS = {"web", "vorschau"}

GROUPS = [
    ("logo/svg", "logo"), ("logo/png", "logo"), ("logo/pdf", "logo"), ("logo/mockups", "mockups"),
    ("farben", "farben"), ("schriften", "schriften"), ("vorlagen/instagram", "instagram"),
    ("vorlagen/druck", "druck"), ("folierung", "folierung"), ("favicon", "favicon"),
]


def files_for_zip():
    for p in sorted(ASSETS.rglob("*")):
        if p.is_dir() or p.name in (ZIP_NAME, PRINT_ZIP, "aurelia-beauty-folierung-druckdaten.zip") or p.name == "manifest.json":
            continue
        rel = p.relative_to(ASSETS)
        if rel.parts[0] in SKIP_DIRS or (len(rel.parts) > 1 and rel.parts[1] in SKIP_DIRS):
            continue
        if p.suffix == ".webp" and rel.parts[0] == "logo":
            continue  # web previews only
        yield p, rel


PRINT_README = """Aurelia Beauty, Druckpaket

Inhalt
  druckdaten/  Visitenkarte 85 x 55, Gutschein DL 210 x 99, Terminkarte 85 x 55,
               Treuekarte 85 x 55, Dankeskarte A6 quer 148 x 105, Aufkleber rund 50 mm
  logo/        Logo in Pfaden als PDF (CMYK) und SVG, je in Tiefe, Beige und Creme
  farben/      Farbwerte als TXT und ASE (Adobe)

Druckdaten
  - Ein PDF je Drucksache, CMYK, 3 mm Beschnitt rundum, TrimBox und BleedBox gesetzt (kein zertifiziertes PDF/X)
  - Schriften eingebettet (Italiana, DM Sans), Logo in Pfaden
  - Aufkleber: Schnittkontur als Sonderfarbe CutContour, ueberdruckend
  - Papier laut Brand Board: matt 350 g, alles in einer Bestellung
  - QR-Code auf Visitenkarte und Gutschein fuehrt auf https://aureliabeauty.ch/termin

Farben (CMYK sind Naeherungswerte aus sRGB, bitte auf Ihr Papier abstimmen)
  Nacht   #2A2B22  CMYK 67 61 75 82   dunkle Vorderseiten
  Beige   #DDCDB0  CMYK 13 17 33 0    Rueckseiten, Logo auf Nacht
  Moos    #595C49  CMYK 61 50 76 39   Text auf Beige
  Creme   #F4EFE6  CMYK 3 4 9 0       Felder im Gutschein

Fragen zu den Dateien: Fairweb, dani@fairweb.ch
Studio: Aurelia Beauty, Natalija Rajkovic, Mythencenterstrasse 18, 6438 Ibach, 076 543 21 32
"""


def build_print_zip():
    zpath = ASSETS / PRINT_ZIP
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        root = "Aurelia Beauty Druckpaket/"
        z.writestr(root + "LIESMICH-DRUCKEREI.txt", PRINT_README)
        for p in sorted((ASSETS / "vorlagen/druck").glob("*.pdf")):
            z.write(p, root + "druckdaten/" + p.name)
        for sub in ("pdf", "svg"):
            for p in sorted((ASSETS / "logo" / sub).glob("*")):
                z.write(p, root + "logo/" + p.name)
        for p in sorted((ASSETS / "farben").glob("*")):
            if p.suffix in (".txt", ".ase"):
                z.write(p, root + "farben/" + p.name)
    return {"path": f"assets/{PRINT_ZIP}", "bytes": zpath.stat().st_size}


def build():
    zpath = ASSETS / ZIP_NAME
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in files_for_zip():
            z.write(p, f"Aurelia Beauty Brand Assets/{rel.as_posix()}")
        z.writestr("Aurelia Beauty Brand Assets/LIESMICH.txt",
                   "Aurelia Beauty, Brand Assets\n\nlogo/      Logo als SVG, PNG (512/1024/2048 px, transparent) und PDF\n"
                   "farben/    Farben als ASE (Adobe), CSS, JSON und TXT. CMYK sind Naeherungswerte.\n"
                   "schriften/ Italiana und DM Sans (SIL Open Font License)\n"
                   "vorlagen/  Instagram (SVG editierbar, PNG) und Druckvorlagen (PDF, CMYK, 3 mm Beschnitt)\n"
                   "favicon/   Favicons und Open-Graph-Bild\n")
    entries = []
    for folder, group in GROUPS:
        for p in sorted((ASSETS / folder).glob("*")):
            if p.is_dir() or p.suffix == ".webp":
                continue
            entries.append({"path": f"assets/{p.relative_to(ASSETS).as_posix()}", "group": group,
                            "name": p.name, "ext": p.suffix.lstrip(".").upper(), "bytes": p.stat().st_size})
    manifest = {"zip": {"path": f"assets/{ZIP_NAME}", "bytes": zpath.stat().st_size},
                "print_zip": build_print_zip(), "files": entries}
    (ASSETS / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    write_offline()


def write_offline():
    """Mirror of i18n.json + manifest.json for opening index.html straight from disk (file://)."""
    i18n_path = PORTAL / "i18n.json"
    if not i18n_path.exists():
        return
    import base64
    fonts = {k: base64.b64encode((ASSETS / "schriften/web" / f).read_bytes()).decode()
             for k, f in [("italiana", "italiana.woff2"), ("dmsans", "dmsans-var.woff2")]}
    data = {"i18n": json.loads(i18n_path.read_text()), "fonts": fonts}
    (PORTAL / "js").mkdir(exist_ok=True)
    (PORTAL / "js/offline-data.js").write_text(
        "/* Automatisch erzeugt aus i18n.json und den Webschriften (tools/aurelia/build_index.py).\n"
        "   Wird nur genutzt, wenn index.html direkt von der Festplatte geoeffnet wird. */\n"
        "window.AURELIA_OFFLINE = " + json.dumps(data, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    build()

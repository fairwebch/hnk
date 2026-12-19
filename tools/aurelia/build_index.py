"""Writes assets/manifest.json, the «Alles herunterladen» zip and the offline data file."""
import json
import zipfile

from brandlib import ASSETS, PORTAL

ZIP_NAME = "aurelia-beauty-brand-assets.zip"
SKIP_DIRS = {"web", "vorschau"}

GROUPS = [
    ("logo/svg", "logo"), ("logo/png", "logo"), ("logo/pdf", "logo"), ("logo/mockups", "mockups"),
    ("farben", "farben"), ("schriften", "schriften"), ("vorlagen/instagram", "instagram"),
    ("vorlagen/druck", "druck"), ("favicon", "favicon"),
]


def files_for_zip():
    for p in sorted(ASSETS.rglob("*")):
        if p.is_dir() or p.name == ZIP_NAME or p.name == "manifest.json":
            continue
        rel = p.relative_to(ASSETS)
        if rel.parts[0] in SKIP_DIRS or (len(rel.parts) > 1 and rel.parts[1] in SKIP_DIRS):
            continue
        if p.suffix == ".webp" and rel.parts[0] == "logo":
            continue  # web previews only
        yield p, rel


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
    manifest = {"zip": {"path": f"assets/{ZIP_NAME}", "bytes": zpath.stat().st_size}, "files": entries}
    (ASSETS / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    write_offline()


def write_offline():
    """Mirror of i18n.json + manifest.json for opening index.html straight from disk (file://)."""
    i18n_path = PORTAL / "i18n.json"
    if not i18n_path.exists():
        return
    import base64
    fonts = {k: base64.b64encode((ASSETS / "web/fonts" / f).read_bytes()).decode()
             for k, f in [("italiana", "italiana.woff2"), ("dmsans", "dmsans-var.woff2")]}
    data = {"i18n": json.loads(i18n_path.read_text()), "fonts": fonts}
    (PORTAL / "js").mkdir(exist_ok=True)
    (PORTAL / "js/offline-data.js").write_text(
        "/* Automatisch erzeugt aus i18n.json und den Webschriften (tools/aurelia/build_index.py).\n"
        "   Wird nur genutzt, wenn index.html direkt von der Festplatte geoeffnet wird. */\n"
        "window.AURELIA_OFFLINE = " + json.dumps(data, ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    build()

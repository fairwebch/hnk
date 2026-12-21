"""Builds every downloadable asset of the Aurelia Beauty brand portal.

Run:  python3 tools/aurelia/build_assets.py
Needs: fonttools, brotli, cairosvg, pillow, reportlab (pip install ...)
Fonts for rendering live SVG text must be installed (~/.fonts).
"""
import io
import json
import shutil
import struct
import zipfile

import cairosvg
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from PIL import Image, ImageCms

import brandlib as B
from brandlib import ASSETS, COLORS, DMSANS, DMSANS_MED, FONTS, HEX, ITALIANA, TRACK

LOGO_COLORS = {"dunkel": HEX["tief"], "beige": HEX["beige"], "creme": HEX["creme"]}
VARIANTS = ["stacked", "horizontal", "monogram"]
VARIANT_FILE = {"stacked": "zweizeilig", "horizontal": "einzeilig", "monogram": "monogramm"}
PNG_SIZES = [512, 1024, 2048]


def clean():
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    for sub in ["logo/svg", "logo/png", "logo/pdf", "logo/mockups", "farben", "schriften",
                "vorlagen/instagram", "vorlagen/druck", "vorlagen/vorschau", "favicon", "schriften/web"]:
        (ASSETS / sub).mkdir(parents=True, exist_ok=True)


def png_from_svg(svg, path, width=None, height=None, bg=None):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(path), output_width=width,
                     output_height=height, background_color=bg)


# ---------------------------------------------------------------- logos
def build_logos():
    for v in VARIANTS:
        for cname, col in LOGO_COLORS.items():
            base = f"aurelia-beauty-{VARIANT_FILE[v]}-{cname}"
            svg = B.logo_svg(v, col)
            (ASSETS / "logo/svg" / f"{base}.svg").write_text(svg)
            for size in PNG_SIZES:
                # size = longest side in px, transparent background
                paths, w, h, cap = B.logo_geometry(v)
                if w >= h:
                    png_from_svg(svg, ASSETS / "logo/png" / f"{base}-{size}.png", width=size)
                else:
                    png_from_svg(svg, ASSETS / "logo/png" / f"{base}-{size}.png", height=size)
            # logo PDF in CMYK comes from build_print.logo_pdfs()


# ---------------------------------------------------------------- favicon / og
def mono_square(size, fg, bg, glyph_ratio, stroke=0.0, radius=0):
    paths, w, h, cap = B.logo_geometry("monogram")
    gh = size * glyph_ratio
    s = gh / h
    tx = (size - w * s) / 2
    ty = (size - h * s) / 2
    body = "".join(f'<path d="{d}"/>' for d in paths)
    st = f' stroke="{fg}" stroke-width="{stroke / s:.2f}" stroke-linejoin="round"' if stroke else ""
    bgrect = f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'{bgrect}<g fill="{fg}"{st} transform="translate({tx:.2f} {ty:.2f}) scale({s:.4f})">{body}</g></svg>')


def build_favicons():
    fav = ASSETS / "favicon"
    # SVG favicon adapts to dark browser UI
    paths, w, h, cap = B.logo_geometry("monogram")
    s = 26 / h
    body = "".join(f'<path d="{d}"/>' for d in paths)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
           f'<style>.bg{{fill:{HEX["creme"]}}}.fg{{fill:{HEX["tief"]};stroke:{HEX["tief"]}}}'
           f'@media (prefers-color-scheme:dark){{.bg{{fill:{HEX["tief"]}}}.fg{{fill:{HEX["creme"]};stroke:{HEX["creme"]}}}}}</style>'
           f'<rect class="bg" width="32" height="32" rx="4"/>'
           f'<g class="fg" stroke-width="{0.9 / s:.2f}" stroke-linejoin="round" transform="translate({(32 - w * s) / 2:.2f} {(32 - h * s) / 2:.2f}) scale({s:.4f})">{body}</g></svg>')
    (fav / "favicon.svg").write_text(svg)
    # small sizes get a hairline stroke so the thin Italiana strokes survive
    png_from_svg(mono_square(32, HEX["tief"], HEX["creme"], 0.8, stroke=0.9, radius=4), fav / "favicon-32.png")
    png_from_svg(mono_square(16, HEX["tief"], HEX["creme"], 0.84, stroke=0.6, radius=2), fav / "favicon-16.png")
    png_from_svg(mono_square(48, HEX["tief"], HEX["creme"], 0.8, stroke=1.2, radius=6), fav / "favicon-48.png")
    png_from_svg(mono_square(180, HEX["tief"], HEX["creme"], 0.62, stroke=2), fav / "apple-touch-icon.png")
    png_from_svg(mono_square(512, HEX["tief"], HEX["creme"], 0.46, stroke=4), fav / "icon-512-maskable.png")
    png_from_svg(mono_square(192, HEX["tief"], HEX["creme"], 0.6, stroke=2), fav / "icon-192.png")
    imgs = [Image.open(fav / f"favicon-{n}.png").convert("RGBA") for n in (16, 32, 48)]
    imgs[2].save(fav / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=imgs[:2])
    manifest = {
        "name": "Aurelia Beauty Brand Portal", "short_name": "Aurelia",
        "icons": [
            {"src": "/assets/favicon/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/assets/favicon/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        "background_color": HEX["creme"], "theme_color": HEX["creme"], "display": "browser",
    }
    (fav / "site.webmanifest").write_text(json.dumps(manifest, indent=2))

    # Open Graph 1200x630
    W, H = 1200, 630
    logo, lw, lh = B.logo_group("stacked", HEX["tief"], W / 2, 0, target_width=560)
    y = (H - lh) / 2 - 30
    logo, lw, lh = B.logo_group("stacked", HEX["tief"], W / 2, y, target_width=560)
    cap, _ = B.text_group(DMSANS, "BRAND PORTAL", 18, HEX["oliv"], W / 2, H - 70, TRACK, "middle")
    og = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
          f'<rect width="{W}" height="{H}" fill="{HEX["creme"]}"/>'
          f'<rect x="40" y="40" width="{W - 80}" height="{H - 80}" fill="none" stroke="{HEX["beige"]}" stroke-width="1.5"/>'
          f'{logo}{cap}</svg>')
    (fav / "og-image.svg").write_text(og)
    png_from_svg(og, fav / "og-image.png")


# ---------------------------------------------------------------- colours
def cmyk_values():
    prof = ImageCms.ImageCmsProfile(str(B.HERE / "default_cmyk.icc"))
    srgb = ImageCms.createProfile("sRGB")
    t = ImageCms.buildTransform(srgb, prof, "RGB", "CMYK", renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
    out = {}
    for k, h, *_ in COLORS:
        rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        c = ImageCms.applyTransform(Image.new("RGB", (1, 1), rgb), t).getpixel((0, 0))
        out[k] = {"hex": "#" + h, "rgb": list(rgb), "cmyk": [round(v / 2.55) for v in c]}
    return out


def rel_lum(h):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted([rel_lum(a), rel_lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def write_ase(path, vals):
    def s16(txt):
        t = (txt + "\0").encode("utf-16-be")
        return struct.pack(">H", len(t) // 2) + t
    blocks = []
    grp = s16("Aurelia Beauty Paleta 2")
    blocks.append(struct.pack(">HI", 0xC001, len(grp)) + grp)
    for k, h, name_de, *_ in COLORS:
        r, g, b = vals[k]["rgb"]
        body = s16(f"{name_de} #{h}") + b"RGB " + struct.pack(">fff", r / 255, g / 255, b / 255) + struct.pack(">H", 2)
        blocks.append(struct.pack(">HI", 0x0001, len(body)) + body)
    blocks.append(struct.pack(">HI", 0xC002, 0))
    data = b"ASEF" + struct.pack(">HHI", 1, 0, len(blocks)) + b"".join(blocks)
    path.write_bytes(data)


def build_colors():
    vals = cmyk_values()
    d = ASSETS / "farben"
    write_ase(d / "aurelia-beauty-farben.ase", vals)
    css = [":root {", "  /* Aurelia Beauty, Paleta 2 */"]
    for k, h, name_de, *_ in COLORS:
        css.append(f"  --aurelia-{k}: #{h}; /* {name_de} */")
    css += ["", "  /* Schriften */",
            "  --aurelia-font-display: 'Italiana', 'Times New Roman', serif;",
            "  --aurelia-font-text: 'DM Sans', system-ui, sans-serif;",
            "  --aurelia-tracking-logo: 0.2em;", "}"]
    (d / "aurelia-beauty-farben.css").write_text("\n".join(css) + "\n")
    data = []
    for k, h, name_de, name_en, role_de, role_en in COLORS:
        v = vals[k]
        data.append({"key": k, "name_de": name_de, "name_en": name_en, "role_de": role_de, "role_en": role_en,
                     "hex": v["hex"], "rgb": v["rgb"], "cmyk": v["cmyk"],
                     "contrast_on_creme": round(contrast(v["hex"], HEX["creme"]), 2),
                     "contrast_on_tief": round(contrast(v["hex"], HEX["tief"]), 2)})
    (d / "aurelia-beauty-farben.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))
    txt = ["Aurelia Beauty, Farben Paleta 2", "CMYK = Naeherungswert (sRGB nach CMYK, relativ farbmetrisch).",
           "Vor dem Druck mit der Druckerei auf das Papier abstimmen (z. B. PSO Coated v3 / FOGRA51).", ""]
    for e in data:
        txt.append(f"{e['name_de']:<10} {e['hex']}  RGB {e['rgb'][0]} {e['rgb'][1]} {e['rgb'][2]}  "
                   f"CMYK {e['cmyk'][0]} {e['cmyk'][1]} {e['cmyk'][2]} {e['cmyk'][3]}")
    (d / "aurelia-beauty-farben.txt").write_text("\n".join(txt) + "\n")
    return data


# ---------------------------------------------------------------- fonts
LICENSE_NOTE = """Aurelia Beauty, Schriften

Italiana (Logo, Titel) und DM Sans (Text) stehen unter der SIL Open Font
License 1.1 (OFL). Sie duerfen frei verwendet, eingebettet und weitergegeben
werden, auch kommerziell. Die Lizenztexte liegen bei.

Installation
macOS: Datei doppelklicken, «Installieren».
Windows: Rechtsklick, «Installieren» oder «Fuer alle Benutzer installieren».

Web (Google Fonts):
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300..600&family=Italiana&display=swap" rel="stylesheet">

Hinweis: Italiana hat keine Zeichen fuer c-hacek, s-hacek, z-hacek, c-akut
und d-strich (kroatisch/bosnisch). Fuer solche Namen DM Sans verwenden.
"""

GOOGLE_CSS = """/* Aurelia Beauty, Schriften einbinden */
/* 1. Im <head>: */
/*
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300..600&family=Italiana&display=swap" rel="stylesheet">
*/

/* 2. Im CSS: */
:root {
  --aurelia-font-display: 'Italiana', 'Times New Roman', serif;
  --aurelia-font-text: 'DM Sans', system-ui, sans-serif;
}
h1, h2, h3, .logo {
  font-family: var(--aurelia-font-display);
  font-weight: 400;
  letter-spacing: 0.04em;
}
.logo { letter-spacing: 0.2em; text-transform: uppercase; }
body {
  font-family: var(--aurelia-font-text);
  font-weight: 400;
  line-height: 1.6;
}
.label {
  font-family: var(--aurelia-font-text);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.2em;
  font-size: 0.75rem;
}
"""


def subset_woff2(src, dst, keep_var=False):
    f = TTFont(str(src))
    opts = Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga", "calt", "ccmp", "locl", "mark", "mkmk", "tnum"]
    opts.name_IDs = ["*"]
    sub = Subsetter(opts)
    unicodes = list(range(0x20, 0x7F)) + list(range(0xA0, 0x180)) + [0x2013, 0x2014, 0x2018, 0x2019, 0x201A,
                                                                    0x201C, 0x201D, 0x201E, 0x2022, 0x2026,
                                                                    0x2039, 0x203A, 0x20AC, 0x2192, 0x2190, 0x2193, 0x2197]
    sub.populate(unicodes=unicodes)
    sub.subset(f)
    f.flavor = "woff2"
    f.save(str(dst))


def build_fonts():
    from fontTools.varLib import instancer
    d = ASSETS / "schriften"
    zpath = d / "aurelia-beauty-schriften.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(FONTS / "Italiana-Regular.ttf", "Italiana/Italiana-Regular.ttf")
        z.write(FONTS / "OFL-Italiana.txt", "Italiana/OFL.txt")
        for n in ["Light", "Regular", "Medium", "SemiBold", "Italic"]:
            z.write(FONTS / f"DMSans-{n}.ttf", f"DM Sans/static/DMSans-{n}.ttf")
        z.write(FONTS / "DMSans[opsz,wght].ttf", "DM Sans/variabel/DMSans[opsz,wght].ttf")
        z.write(FONTS / "DMSans-Italic[opsz,wght].ttf", "DM Sans/variabel/DMSans-Italic[opsz,wght].ttf")
        z.write(FONTS / "OFL-DMSans.txt", "DM Sans/OFL.txt")
        z.writestr("LIESMICH.txt", LICENSE_NOTE)
        z.writestr("aurelia-schriften.css", GOOGLE_CSS)
    (d / "aurelia-beauty-schriften.css").write_text(GOOGLE_CSS)
    (d / "OFL-Italiana.txt").write_bytes((FONTS / "OFL-Italiana.txt").read_bytes())
    (d / "OFL-DMSans.txt").write_bytes((FONTS / "OFL-DMSans.txt").read_bytes())
    # self-hosted web fonts for the portal (no Google request, revDSG friendly)
    web = ASSETS / "schriften/web"  # self-hosted, loaded by css/portal.css
    subset_woff2(FONTS / "Italiana-Regular.ttf", web / "italiana.woff2")
    vf = TTFont(str(FONTS / "DMSans[opsz,wght].ttf"))
    vf = instancer.instantiateVariableFont(vf, {"opsz": 14, "wght": (300, 600)})
    tmp = B.HERE / "_dmsans-var.ttf"
    vf.save(str(tmp))
    subset_woff2(tmp, web / "dmsans-var.woff2")
    tmp.unlink()


# ---------------------------------------------------------------- templates (SVG + PNG)
def svg_doc(w, h, inner, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n<title>{title}</title>\n'
            f'<!-- Editierbar: Texte sind echte Textfelder in Italiana und DM Sans (Schriften installieren). '
            f'Fotofläche: Element mit id="foto" durch ein Bild ersetzen. Logo ist in Pfade umgewandelt. -->\n'
            f'{inner}\n</svg>\n')


def t(text, x, y, size, color, family="DM Sans", weight=400, ls=0.0, anchor="start", upper=False, extra=""):
    fam = "Italiana, serif" if family == "Italiana" else "'DM Sans', sans-serif"
    tt = text.upper() if upper else text
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{ls * size:.1f}" text-anchor="{anchor}" fill="{color}"{extra}>{tt}</text>')


def photo(x, y, w, h, label, dark=False):
    fill = HEX["sand"]
    stroke = HEX["beige"]
    lab = HEX["oliv"]
    return (f'<g id="foto"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
            f'<rect x="{x + 24}" y="{y + 24}" width="{w - 48}" height="{h - 48}" fill="none" stroke="{stroke}" stroke-width="2"/>'
            f'{t("FOTO", x + w / 2, y + h / 2 - 6, 22, lab, weight=500, ls=0.2, anchor="middle")}'
            f'{t(label, x + w / 2, y + h / 2 + 30, 22, lab, anchor="middle")}</g>')


def instagram_templates():
    C = HEX
    out = []
    W = 1080
    # Post 1: Ankündigung, creme
    mono, mw, mh = B.logo_group("monogram", C["tief"], W / 2, 120, target_height=70)
    inner = (f'<rect width="{W}" height="{W}" fill="{C["creme"]}"/>{mono}'
             f'{t("Neu im Studio", W / 2, 470, 104, C["tief"], "Italiana", anchor="middle", ls=0.04)}'
             f'<line x1="{W / 2 - 60}" y1="540" x2="{W / 2 + 60}" y2="540" stroke="{C["oliv"]}" stroke-width="2"/>'
             f'{t("[Behandlung oder Angebot]", W / 2, 620, 36, C["text"], anchor="middle")}'
             f'{t("Termine im Studio oder per Nachricht", W / 2, 672, 36, C["text"], anchor="middle")}'
             f'{t("Mythen Center Ibach", W / 2, 950, 22, C["oliv"], weight=500, ls=0.2, anchor="middle", upper=True)}')
    out.append(("instagram-post-1-ankuendigung", W, W, inner, "Instagram Post 1, Ankündigung"))
    # Post 2: Foto + Band
    logo, lw, lh = B.logo_group("horizontal", C["tief"], W / 2, 905, target_width=420)
    inner = (f'<rect width="{W}" height="{W}" fill="{C["creme"]}"/>'
             f'{photo(0, 0, W, 760, "Arbeit im Detail, Tageslicht, Quadrat")}'
             f'{t("Zeit für deine Hände", W / 2, 850, 52, C["tief"], "Italiana", anchor="middle", ls=0.03)}'
             f'{logo}')
    out.append(("instagram-post-2-foto", W, W, inner, "Instagram Post 2, Foto mit Titel"))
    # Post 3: dunkel, Info
    mono, mw, mh = B.logo_group("monogram", C["beige"], W / 2, 130, target_height=64)
    inner = (f'<rect width="{W}" height="{W}" fill="{C["tief"]}"/>'
             f'<rect x="48" y="48" width="{W - 96}" height="{W - 96}" fill="none" stroke="{C["oliv"]}" stroke-width="2"/>{mono}'
             f'{t("Öffnungszeiten", W / 2, 400, 92, C["creme"], "Italiana", anchor="middle", ls=0.04)}'
             f'{t("Dienstag bis Freitag", W / 2, 520, 38, C["beige"], anchor="middle")}'
             f'{t("[Zeiten eintragen]", W / 2, 574, 38, C["beige"], anchor="middle")}'
             f'{t("Samstag", W / 2, 670, 38, C["beige"], anchor="middle")}'
             f'{t("[Zeiten eintragen]", W / 2, 724, 38, C["beige"], anchor="middle")}'
             f'{t("Nails · Lashes · Brows · PMU", W / 2, 930, 22, C["beige"], weight=500, ls=0.2, anchor="middle", upper=True)}')
    out.append(("instagram-post-3-info-dunkel", W, W, inner, "Instagram Post 3, Info dunkel"))
    # Stories
    H = 1920
    logo, lw, lh = B.logo_group("horizontal", C["tief"], W / 2, 1700, target_width=480)
    inner = (f'<rect width="{W}" height="{H}" fill="{C["creme"]}"/>'
             f'{photo(0, 0, W, 1340, "Hände, Nagelfarbe, Tageslicht, Hochformat")}'
             f'{t("Frisch gemacht", W / 2, 1490, 96, C["tief"], "Italiana", anchor="middle", ls=0.04)}'
             f'{t("[Behandlung, Farbe]", W / 2, 1570, 38, C["text"], anchor="middle")}{logo}')
    out.append(("instagram-story-1-foto", W, H, inner, "Instagram Story 1, Foto"))
    mono, mw, mh = B.logo_group("monogram", C["tief"], W / 2, 220, target_height=80)
    rows = ""
    days = [("Dienstag", "[Zeit]"), ("Mittwoch", "[Zeit]"), ("Freitag", "[Zeit]")]
    for i, (dname, time) in enumerate(days):
        y = 860 + i * 190
        rows += (f'<line x1="120" y1="{y - 80}" x2="{W - 120}" y2="{y - 80}" stroke="{C["beige"]}" stroke-width="2"/>'
                 f'{t(dname, 120, y, 56, C["tief"], "Italiana", ls=0.04)}'
                 f'{t(time, W - 120, y, 38, C["text"], anchor="end")}')
    inner = (f'<rect width="{W}" height="{H}" fill="{C["creme"]}"/>{mono}'
             f'{t("Freie Termine", W / 2, 600, 112, C["tief"], "Italiana", anchor="middle", ls=0.04)}{rows}'
             f'<line x1="120" y1="1350" x2="{W - 120}" y2="1350" stroke="{C["beige"]}" stroke-width="2"/>'
             f'{t("Antworte direkt auf diese Story", W / 2, 1520, 36, C["text"], anchor="middle")}'
             f'{t("Mythen Center Ibach", W / 2, 1760, 24, C["oliv"], weight=500, ls=0.2, anchor="middle", upper=True)}')
    out.append(("instagram-story-2-termine", W, H, inner, "Instagram Story 2, Freie Termine"))
    logo, lw, lh = B.logo_group("stacked", C["creme"], W / 2, 520, target_width=720)
    inner = (f'<rect width="{W}" height="{H}" fill="{C["tief"]}"/>'
             f'<rect x="60" y="60" width="{W - 120}" height="{H - 120}" fill="none" stroke="{C["oliv"]}" stroke-width="2"/>{logo}'
             f'<line x1="{W / 2 - 60}" y1="1080" x2="{W / 2 + 60}" y2="1080" stroke="{C["beige"]}" stroke-width="2"/>'
             f'{t("Termin buchen", W / 2, 1220, 80, C["creme"], "Italiana", anchor="middle", ls=0.04)}'
             f'{t("Link in der Bio", W / 2, 1300, 38, C["beige"], anchor="middle")}'
             f'{t("Mythen Center, 6438 Ibach SZ", W / 2, 1740, 24, C["beige"], weight=500, ls=0.2, anchor="middle", upper=True)}')
    out.append(("instagram-story-3-buchen-dunkel", W, H, inner, "Instagram Story 3, Termin buchen"))

    d = ASSETS / "vorlagen/instagram"
    for name, w, h, inner, title in out:
        svg = svg_doc(w, h, inner, title)
        (d / f"{name}.svg").write_text(svg)
        png_from_svg(svg, d / f"{name}.png")
        im = Image.open(d / f"{name}.png").convert("RGB")
        im.thumbnail((540, 960))
        im.save(ASSETS / "vorlagen/vorschau" / f"{name}.webp", "WEBP", quality=82)
    return [o[0] for o in out]


def instagram_profile():
    """Profilbild wie der runde Aufkleber: Ring bei 88 % des Radius, Logo zweizeilig ohne Leistungen,
    Logobreite 59 % des Durchmessers. Instagram schneidet das Quadrat rund zu."""
    W = 1080
    mix = lambda f, b, a: "#%02X%02X%02X" % tuple(round(int(f[i:i + 2], 16) * a + int(b[i:i + 2], 16) * (1 - a))
                                                  for i in (1, 3, 5))
    nacht = "#2A2B22"  # Druck-Dunkel aus dem Board, wie Aufkleber und Karten
    specs = [("instagram-profilbild-dunkel", nacht, HEX["beige"], mix(HEX["beige"], nacht, 0.45), "Instagram Profilbild, dunkel"),
             ("instagram-profilbild-hell", HEX["creme"], HEX["tief"], mix(HEX["tief"], HEX["creme"], 0.35), "Instagram Profilbild, hell")]
    d = ASSETS / "vorlagen/instagram"
    names = []
    for name, bg, fg, ring, title in specs:
        _, lw, lh = B.logo_group("stacked_plain", fg, W / 2, 0, target_width=W * 0.5924)
        logo, lw, lh = B.logo_group("stacked_plain", fg, W / 2, (W - lh) / 2, target_width=W * 0.5924)
        inner = (f'<rect width="{W}" height="{W}" fill="{bg}"/>'
                 f'<circle cx="{W / 2}" cy="{W / 2}" r="{W / 2 * 0.88:.1f}" fill="none" stroke="{ring}" stroke-width="{W * 0.0052:.1f}"/>{logo}')
        svg = svg_doc(W, W, inner, title)
        (d / f"{name}.svg").write_text(svg)
        png_from_svg(svg, d / f"{name}.png")
        im = Image.open(d / f"{name}.png").convert("RGB")
        im.thumbnail((540, 540))
        im.save(ASSETS / "vorlagen/vorschau" / f"{name}.webp", "WEBP", quality=86)
        names.append(name)
    return names


# ---------------------------------------------------------------- mockups
def build_mockups():
    C = HEX
    W, H = 1600, 1000
    specs = [
        ("logo-auf-creme", C["creme"], "stacked", C["tief"]),
        ("logo-auf-beige", C["beige"], "stacked", C["tief"]),
        ("logo-auf-dunkel", C["tief"], "stacked", C["creme"]),
    ]
    for name, bg, v, fg in specs:
        logo, lw, lh = B.logo_group(v, fg, W / 2, 0, target_width=760)
        logo, lw, lh = B.logo_group(v, fg, W / 2, (H - lh) / 2, target_width=760)
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="{bg}"/>{logo}</svg>'
        out = ASSETS / "logo/mockups" / f"{name}.png"
        png_from_svg(svg, out)
        im = Image.open(out).convert("RGB")
        im.save(ASSETS / "logo/mockups" / f"{name}.webp", "WEBP", quality=85)
    # on a photo: the salon entrance visual from the Brand Board (board/ulaz-salona.jpg),
    # cropped to the 16:10 frame of the other examples
    im = Image.open(B.HERE / "board/ulaz-salona.jpg").convert("RGB")
    w, h = im.size
    ch = round(w * 10 / 16)
    top = round((h - ch) * 0.45)
    im = im.crop((0, top, w, top + ch)).resize((W, H), Image.LANCZOS)
    im.save(ASSETS / "logo/mockups/logo-auf-foto.png", optimize=True)
    im.save(ASSETS / "logo/mockups/logo-auf-foto.webp", "WEBP", quality=85)


if __name__ == "__main__":
    clean()
    build_logos()
    print("logos")
    build_favicons()
    print("favicons")
    data = build_colors()
    print("colors")
    build_fonts()
    print("fonts")
    names = instagram_templates()
    print("instagram", names)
    print("profilbild", instagram_profile())
    build_mockups()
    print("mockups")
    import build_print
    build_print.build(data)
    print("print")
    import build_folierung
    build_folierung.to_portal()
    print("folierung")
    import build_index
    build_index.build()
    print("zip + manifest")

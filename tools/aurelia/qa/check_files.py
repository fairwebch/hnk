"""Technical QA: every link in index.html exists and opens; logo SVGs are outlines;
print PDFs have the right trim size, 3 mm bleed and CMYK only.
    python3 tools/aurelia/qa/check_files.py
"""
import re
import sys
import zipfile
import zlib
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

import pypdfium2 as pdfium
from PIL import Image

ROOT = Path(__file__).resolve().parents[3] / "aurelia-brand-portal"
MM = 72 / 25.4
PRINT = {
    "visitenkarte-85x55": (85, 55), "terminkarte-85x55": (85, 55), "treuekarte-85x55": (85, 55),
    "gutschein-dl-210x99": (210, 99), "dankeskarte-a6": (148, 105), "sticker-rund-50mm": (50, 50),
}
errors, ok = [], []


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ("href", "src"):
            v = a.get(k)
            if v and not v.startswith(("#", "mailto:", "http", "data:")):
                self.refs.add(v.split("#")[0])


def check_svg(p, logo=False):
    tree = ET.parse(p)
    tags = {el.tag.split("}")[-1] for el in tree.iter()}
    txt = p.read_text()
    if logo:
        if "text" in tags or "tspan" in tags:
            errors.append(f"{p.name}: <text> in logo")
        if re.search(r"font-family|@font-face|<style", txt):
            errors.append(f"{p.name}: font dependency in logo")
        if "path" not in tags:
            errors.append(f"{p.name}: no paths")


def pdf_streams(p):
    raw = p.read_bytes()
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
        s = m.group(1)
        try:
            yield zlib.decompress(s)
        except zlib.error:
            yield s


def check_print_pdf(p):
    key = next((k for k in PRINT if k in p.name), None)
    w, h = PRINT[key]
    doc = pdfium.PdfDocument(str(p))
    for i in range(len(doc)):
        page = doc[i]
        mw, mh = page.get_size()
        trim = page.get_trimbox()
        bleed = page.get_bleedbox()
        tw, th = (trim[2] - trim[0]) / MM, (trim[3] - trim[1]) / MM
        if abs(tw - w) > 0.05 or abs(th - h) > 0.05:
            errors.append(f"{p.name} p{i + 1}: trim {tw:.2f}x{th:.2f} mm, expected {w}x{h}")
        if abs(trim[0] / MM - 3) > 0.05 or abs(mw / MM - (w + 6)) > 0.05:
            errors.append(f"{p.name} p{i + 1}: bleed not 3 mm")
        if abs((bleed[2] - bleed[0]) - mw) > 0.1:
            errors.append(f"{p.name} p{i + 1}: BleedBox != MediaBox")
    rgb_ops = 0
    for s in pdf_streams(p):
        rgb_ops += len(re.findall(rb"(?:^|\s)[\d.]+ [\d.]+ [\d.]+ (?:rg|RG)(?=\s)", s))
    raw = p.read_bytes()
    if rgb_ops or b"/DeviceRGB" in raw:
        errors.append(f"{p.name}: RGB colour found ({rgb_ops} ops)")
    fonts_embedded = raw.count(b"/FontFile2") + raw.count(b"/FontFile3") + raw.count(b"/FontFile")
    ok.append(f"{p.name}: {len(doc)} pages, {w}x{h} mm + 3 mm bleed, CMYK, embedded fonts: {fonts_embedded > 0}")


def main():
    html = (ROOT / "index.html").read_text()
    lp = Links()
    lp.feed(html)
    for ref in sorted(lp.refs):
        p = ROOT / ref
        if not p.is_file():
            errors.append(f"missing: {ref}")
            continue
        try:
            suf = p.suffix.lower()
            if suf == ".svg":
                check_svg(p, logo="/logo/svg/" in ref)
            elif suf == ".pdf":
                doc = pdfium.PdfDocument(str(p))
                doc[0].render(scale=0.3)
                if "/vorlagen/druck/" in ref:
                    check_print_pdf(p)
                if "/logo/pdf/" in ref:
                    rgb = sum(len(re.findall(rb"(?:^|\s)[\d.]+ [\d.]+ [\d.]+ (?:rg|RG)(?=\s)", st)) for st in pdf_streams(p))
                    if rgb or b"/DeviceRGB" in p.read_bytes():
                        errors.append(f"{ref}: logo PDF not CMYK")
            elif suf in (".png", ".webp", ".ico", ".jpg"):
                Image.open(p).verify()
            elif suf == ".zip":
                with zipfile.ZipFile(p) as z:
                    bad = z.testzip()
                    if bad:
                        errors.append(f"{ref}: corrupt member {bad}")
                    ok.append(f"{ref}: {len(z.namelist())} files, unzip ok")
            elif suf == ".json":
                import json
                json.loads(p.read_text())
        except Exception as ex:  # noqa: BLE001
            errors.append(f"{ref}: {ex}")
    # fonts and other files referenced from CSS, and no external hosts in code
    css = (ROOT / "css/portal.css").read_text()
    for u in re.findall(r'url\("?([^")]+)"?\)', css):
        if not u.startswith("data:") and not (ROOT / "css" / u).resolve().is_file():
            errors.append(f"css url missing: {u}")
    if "font-display: swap" not in css:
        errors.append("css: font-display swap missing")
    for f in ["index.html", "css/portal.css", "js/portal.js"]:
        txt = (ROOT / f).read_text()
        # only the Google Fonts snippet shown as code is allowed (escaped inside <pre>)
        for m in re.finditer(r'(?:src|href)="(https?://[^"]+)"', txt):
            errors.append(f"{f}: external resource {m.group(1)}")
        if re.search(r"url\(\s*['\"]?https?://", txt):
            errors.append(f"{f}: external url() in {f}")
    ok.append("no external resources loaded (Google Fonts only shown as copy snippet)")
    # every logo SVG on disk, not only the linked ones
    for p in sorted((ROOT / "assets/logo/svg").glob("*.svg")):
        check_svg(p, logo=True)
    print(f"{len(lp.refs)} local links checked")
    for o in ok:
        print("  ok", o)
    for e in errors:
        print("  FAIL", e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

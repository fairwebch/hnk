"""Writes aurelia-brand-portal/index.html.

All visible text comes from i18n.json. The German text is pre-filled into the
HTML (fast first paint, works without JavaScript), portal.js swaps languages
from i18n.json at runtime. Re-run after changing structure or i18n.json:
    python3 tools/aurelia/build_html.py
"""
import html
import json

import brandlib as B
from brandlib import ASSETS, HEX, PORTAL

I18N = json.loads((PORTAL / "i18n.json").read_text())
DE = I18N["de"]
MANIFEST = json.loads((ASSETS / "manifest.json").read_text())
COLORDATA = {e["key"]: e for e in json.loads((ASSETS / "farben/aurelia-beauty-farben.json").read_text())}


def g(key, lang=DE):
    v = lang
    for part in key.split("."):
        v = v[part]
    return v


def e(s):
    return html.escape(s, quote=True)


def tx(tag, key, cls="", attrs=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}"{attrs}>{e(g(key))}</{tag}>'


def size_fmt(n):
    if n >= 1024 * 1024:
        return f"{n / 1024 / 1024:.1f} MB"
    return f"{max(1, round(n / 1024))} KB"


# ---------------------------------------------------------------- inline logo symbols
def symbols():
    out = []
    for v, sid in [("stacked", "lg-s"), ("horizontal", "lg-h"), ("monogram", "lg-m")]:
        paths, w, h, cap = B.logo_geometry(v)
        body = "".join(f'<path d="{d}"/>' for d in paths)
        out.append(f'<symbol id="{sid}" viewBox="0 0 {w:.2f} {h:.2f}">{body}</symbol>')
    return '<svg class="sr-only" aria-hidden="true" focusable="false"><defs>' + "".join(out) + "</defs></svg>"


def logo_use(sid, cls, label="Aurelia Beauty"):
    v = {"lg-s": "stacked", "lg-h": "horizontal", "lg-m": "monogram"}[sid]
    _, w, h, _ = B.logo_geometry(v)
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {w:.2f} {h:.2f}" {aria}><use href="#{sid}"/></svg>'


ICON_CHECK = '<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
ICON_CROSS = '<svg class="mark" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
ICON_DL = '<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v8m-3.5-3.5L8 10l3.5-3.5M3 13h10" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'


def dl(href, label, cls="dl"):
    return f'<a class="{cls}" href="{href}" download>{label}</a>'


# ---------------------------------------------------------------- sections
NAV = ["intro", "logo", "farben", "typo", "bild", "ton", "vorlagen", "folierung", "regeln", "downloads", "kontakt"]


def howto():
    steps = [("s1", "#logo"), ("s2", "#farben"), ("s3", "#druckpaket")]
    lis = "".join(
        f'<li><a class="howto-t" href="{href}" data-i18n="howto.{k}_t">{e(g("howto." + k + "_t"))}</a>{tx("p", "howto." + k)}</li>'
        for k, href in steps)
    return f'''
<details class="howto" id="howto" open>
  <summary><span data-i18n="howto.title">{e(g("howto.title"))}</span></summary>
  <ol class="howto-steps">{lis}</ol>
</details>'''


def sec_intro():
    z = MANIFEST["zip"]
    return f'''
<section id="intro" class="section intro" aria-labelledby="intro-h">
  <div class="intro-grid">
    <div class="intro-text">
      {tx("p", "intro.label", "label")}
      {tx("h1", "intro.title", "display", ' id="intro-h"')}
      {tx("p", "intro.lead", "lead")}
      <div class="actions">
        <a class="btn" href="{z["path"]}" download>{ICON_DL}<span data-i18n="intro.cta_all">{e(g("intro.cta_all"))}</span><span class="btn-meta">ZIP, {size_fmt(z["bytes"])}</span></a>
        <a class="link" href="#logo" data-i18n="intro.cta_logo">{e(g("intro.cta_logo"))}</a>
      </div>
    </div>
    <div class="intro-panel">{logo_use("lg-s", "intro-logo")}</div>
  </div>
  <div class="who">
    {tx("h2", "intro.who_title", "label who-t")}
    <ul class="who-list">
      <li>{tx("h3", "intro.who_1_t", "h4")}{tx("p", "intro.who_1")}</li>
      <li>{tx("h3", "intro.who_2_t", "h4")}{tx("p", "intro.who_2")}</li>
      <li>{tx("h3", "intro.who_3_t", "h4")}{tx("p", "intro.who_3")}</li>
    </ul>
    <p class="q">{tx("span", "intro.q_title", "q-t")} <span data-i18n="intro.q_text">{e(g("intro.q_text"))}</span> <a href="mailto:dani@fairweb.ch">dani@fairweb.ch</a>. {tx("span", "intro.updated", "muted")}</p>
  </div>
</section>'''


def sec_logo():
    variants = [("stacked", "zweizeilig"), ("horizontal", "einzeilig"), ("monogram", "monogramm")]
    tiles_bg = {"dunkel": "t-creme", "beige": "t-tief", "creme": "t-oliv"}
    blocks = []
    for v, fname in variants:
        tiles = []
        for c in ["dunkel", "beige", "creme"]:
            base = f"assets/logo/{{}}/aurelia-beauty-{fname}-{c}"
            _, w, h, cap = B.logo_geometry(v)
            pad = cap * 0.25
            iw, ih = round(w + 2 * pad), round(h + 2 * pad)
            links = " ".join([
                dl(base.format("svg") + ".svg", "SVG"),
                dl(base.format("png") + "-512.png", "PNG 512"),
                dl(base.format("png") + "-1024.png", "1024"),
                dl(base.format("png") + "-2048.png", "2048"),
                dl(base.format("pdf") + ".pdf", "PDF"),
            ])
            tiles.append(f'''
        <figure class="logo-tile">
          <div class="tile {tiles_bg[c]} tile-{v}"><img src="{base.format("svg")}.svg" alt="" width="{iw}" height="{ih}" loading="lazy" decoding="async"></div>
          <figcaption>
            <span class="tile-name" data-i18n="logo.col_{c}">{e(g("logo.col_" + c))}</span>
            <span class="tile-use" data-i18n="logo.col_{c}_use">{e(g("logo.col_" + c + "_use"))}</span>
            <span class="dl-row">{links}</span>
          </figcaption>
        </figure>''')
        blocks.append(f'''
    <div class="variant">
      <div class="variant-head">{tx("h3", "logo." + v, "h3")}{tx("p", "logo." + v + "_use", "variant-use")}</div>
      <div class="tiles">{"".join(tiles)}</div>
    </div>''')

    # clear zone diagram
    _, w, h, cap = B.logo_geometry("stacked")
    m = cap
    W, H = w + 2 * m + 2 * 30, h + 2 * m + 2 * 30
    ox, oy = 30 + m, 30 + m
    dash = f'stroke="currentColor" stroke-width="1.2" stroke-dasharray="5 5" fill="none"'
    clear = f'''<svg class="clear-svg" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{e(g("logo.clear_label"))}" data-i18n-attr="aria-label:logo.clear_label">
      <rect x="30" y="30" width="{w + 2 * m:.1f}" height="{h + 2 * m:.1f}" class="cz-fill"/>
      <rect x="30" y="30" width="{w + 2 * m:.1f}" height="{h + 2 * m:.1f}" {dash} class="cz-line"/>
      <rect x="{ox:.1f}" y="{oy:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="currentColor" stroke-width="0.8" class="cz-ink"/>
      <svg x="{ox:.1f}" y="{oy:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="0 0 {w:.2f} {h:.2f}" class="cz-logo"><use href="#lg-s"/></svg>
      <g class="cz-a">
        <rect x="30" y="{oy:.1f}" width="{m:.1f}" height="{cap:.1f}"/>
        <text x="{30 + m / 2:.1f}" y="{oy + cap / 2 + 9:.1f}" text-anchor="middle">A</text>
        <rect x="{ox:.1f}" y="30" width="{cap:.1f}" height="{m:.1f}"/>
        <text x="{ox + cap / 2:.1f}" y="{30 + m / 2 + 9:.1f}" text-anchor="middle">A</text>
        <rect x="{ox + w:.1f}" y="{oy + h - cap:.1f}" width="{m:.1f}" height="{cap:.1f}"/>
        <text x="{ox + w + m / 2:.1f}" y="{oy + h - cap / 2 + 9:.1f}" text-anchor="middle">A</text>
        <rect x="{ox + w - cap:.1f}" y="{oy + h:.1f}" width="{cap:.1f}" height="{m:.1f}"/>
        <text x="{ox + w - cap / 2:.1f}" y="{oy + h + m / 2 + 9:.1f}" text-anchor="middle">A</text>
      </g>
    </svg>'''

    mins = [("stacked", "25 mm", "120 px", "lg-s"), ("horizontal", "35 mm", "160 px", "lg-h"), ("monogram", "6 mm", "24 px", "lg-m")]
    rows = "".join(
        f'<tr><th scope="row"><span data-i18n="logo.{v}">{e(g("logo." + v))}</span></th><td>{p}</td><td>{s}</td></tr>'
        for v, p, s, _ in mins)
    mocks = "".join(
        f'<figure class="mock"><img src="assets/logo/mockups/logo-auf-{k}.webp" alt="" width="1600" height="1000" loading="lazy" decoding="async">'
        f'<figcaption data-i18n="logo.mock_{k}">{e(g("logo.mock_" + k))}</figcaption></figure>'
        for k in ["creme", "beige", "dunkel", "foto"])
    return f'''
<section id="logo" class="section" aria-labelledby="logo-h">
  <header class="sec-head">{tx("h2", "logo.title", "h2", ' id="logo-h"')}{tx("p", "logo.lead", "lead")}</header>
  {"".join(blocks)}
  {tx("p", "logo.png_note", "note")}
  <div class="split">
    <div>
      {tx("h3", "logo.clear_title", "h3")}
      {tx("p", "logo.clear_text")}
      {tx("p", "logo.clear_label", "note")}
    </div>
    <div class="clear-box">{clear}</div>
  </div>
  <div class="split">
    <div>{tx("h3", "logo.min_title", "h3")}{tx("p", "logo.min_text")}</div>
    <div class="table-wrap">
      <table class="table">
        <thead><tr><th scope="col" data-i18n="logo.min_variant">{e(g("logo.min_variant"))}</th><th scope="col" data-i18n="logo.min_print">{e(g("logo.min_print"))}</th><th scope="col" data-i18n="logo.min_screen">{e(g("logo.min_screen"))}</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
    </div>
  </div>
  {tx("h3", "logo.mock_title", "h3 sub")}
  <div class="mocks">{mocks}</div>
</section>'''


def sec_farben():
    swatches = []
    for k in ["creme", "sand", "beige", "oliv", "text", "tief"]:
        c = COLORDATA[k]
        r, gg, b = c["rgb"]
        cy, m, y, kk = c["cmyk"]
        swatches.append(f'''
    <li class="swatch">
      <div class="chip" style="background:{c["hex"]}"></div>
      <div class="sw-body">
        {tx("h3", "farben." + k, "sw-name")}
        {tx("p", "farben." + k + "_role", "sw-role")}
        <dl class="sw-vals">
          <div><dt>HEX</dt><dd><button type="button" class="copy-hex" data-copy="{c["hex"]}" data-copy-label aria-label="{e(g("meta.copy_hex").replace("{v}", c["hex"]))}">{c["hex"]}</button></dd></div>
          <div><dt>RGB</dt><dd>{r} {gg} {b}</dd></div>
          <div><dt>CMYK</dt><dd>{cy} {m} {y} {kk} <span class="approx" data-i18n="farben.approx">{e(g("farben.approx"))}</span></dd></div>
        </dl>
      </div>
    </li>''')
    ratio = f'''
  <div class="ratio" role="img" aria-label="4 : 3 : 2 : 1 : 1">
    <span style="flex:4;background:{HEX["creme"]}"></span><span style="flex:3;background:{HEX["sand"]}"></span><span style="flex:2;background:{HEX["beige"]}"></span><span style="flex:1;background:{HEX["oliv"]}"></span><span style="flex:1;background:linear-gradient(90deg,{HEX["text"]} 50%,{HEX["tief"]} 50%)"></span>
  </div>
  <div class="ratio-legend">
    <span style="flex:4"><i style="background:{HEX["creme"]}"></i>4 <b data-i18n="farben.creme">{e(g("farben.creme"))}</b></span><span style="flex:3"><i style="background:{HEX["sand"]}"></i>3 <b data-i18n="farben.sand">{e(g("farben.sand"))}</b></span><span style="flex:2"><i style="background:{HEX["beige"]}"></i>2 <b data-i18n="farben.beige">{e(g("farben.beige"))}</b></span><span style="flex:1"><i style="background:{HEX["oliv"]}"></i>1 <b data-i18n="farben.oliv">{e(g("farben.oliv"))}</b></span><span style="flex:1"><i style="background:{HEX["tief"]}"></i>1 <b data-i18n="farben.ratio_dark">{e(g("farben.ratio_dark"))}</b></span>
  </div>'''
    pairs = [("tief", "creme", "c_body"), ("text", "creme", "c_body"), ("oliv", "creme", "c_large"),
             ("creme", "tief", "c_body"), ("beige", "tief", "c_body"), ("oliv", "tief", "c_no"), ("beige", "creme", "c_no")]
    rows = []
    for fg, bg, use in pairs:
        ratio_v = B_contrast(HEX[fg], HEX[bg])
        rows.append(
            f'<tr><th scope="row"><span class="aa" aria-hidden="true" style="color:{HEX[fg]};background:{HEX[bg]}"></span> '
            f'<span data-i18n="farben.{fg}">{e(g("farben." + fg))}</span> / <span data-i18n="farben.{bg}">{e(g("farben." + bg))}</span></th>'
            f'<td class="num">{ratio_v:.2f} : 1</td><td data-i18n="farben.{use}">{e(g("farben." + use))}</td></tr>')
    css_snip = (ASSETS / "farben/aurelia-beauty-farben.css").read_text().strip()
    files = " ".join([
        dl("assets/farben/aurelia-beauty-farben.ase", "ASE (Adobe)", "pill"),
        dl("assets/farben/aurelia-beauty-farben.css", "CSS", "pill"),
        dl("assets/farben/aurelia-beauty-farben.json", "JSON", "pill"),
        dl("assets/farben/aurelia-beauty-farben.txt", "TXT", "pill"),
    ])
    return f'''
<section id="farben" class="section" aria-labelledby="farben-h">
  <header class="sec-head">{tx("h2", "farben.title", "h2", ' id="farben-h"')}{tx("p", "farben.lead", "lead")}</header>
  <ul class="swatches">{"".join(swatches)}</ul>
  {tx("p", "farben.approx_note", "note")}
  {tx("p", "farben.nacht_note", "note")}
  {tx("h3", "farben.ratio_title", "h3 sub")}
  {tx("p", "farben.ratio_text")}
  {ratio}
  {tx("h3", "farben.contrast_title", "h3 sub")}
  {tx("p", "farben.contrast_text")}
  <div class="table-wrap">
    <table class="table">
      <thead><tr><th scope="col" data-i18n="farben.c_pair">{e(g("farben.c_pair"))}</th><th scope="col" data-i18n="farben.c_ratio">{e(g("farben.c_ratio"))}</th><th scope="col" data-i18n="farben.c_use">{e(g("farben.c_use"))}</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>
  </div>
  {tx("h3", "farben.files_title", "h3 sub")}
  <p class="pills">{files}</p>
  <details class="more">
    <summary>{tx("span", "farben.code_title")}</summary>
    {tx("p", "farben.css_title", "label small")}
    <div class="code"><pre id="css-colors"><code>{e(css_snip)}</code></pre><button type="button" class="copy-btn" data-copy-target="css-colors" data-i18n="meta.copy">{e(g("meta.copy"))}</button></div>
  </details>
</section>'''


def B_contrast(a, b):
    from build_assets import contrast
    return contrast(a, b)


GOOGLE_LINK = '<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300..600&amp;family=Italiana&amp;display=swap" rel="stylesheet">'


def sec_typo():
    hier = [
        ("h1", "Italiana 400 · 56 px · 1.05", "t-h1", "sample_h1"),
        ("h2", "Italiana 400 · 40 px · 1.1", "t-h2", "sample_h2"),
        ("h3", "Italiana 400 · 26 px · 1.2", "t-h3", "sample_h3"),
        ("lead_l", "DM Sans 300 · 20 px · 1.5", "t-lead", "sample_lead"),
        ("body_l", "DM Sans 400 · 16 px · 1.6", "t-body", "sample_body"),
        ("label_l", "DM Sans 500 · 12 px · 0.2em", "t-label", "sample_label"),
    ]
    rows = "".join(
        f'<li class="hier-row"><div class="hier-meta">{tx("span", "typo." + k, "hier-name")}<span class="hier-spec">{spec}</span></div>'
        f'{tx("p", "typo." + s, cls)}</li>' for k, spec, cls, s in hier)
    css_snip = (ASSETS / "schriften/aurelia-beauty-schriften.css").read_text().split("/* 2. Im CSS: */")[1].strip()
    return f'''
<section id="typo" class="section" aria-labelledby="typo-h">
  <header class="sec-head">{tx("h2", "typo.title", "h2", ' id="typo-h"')}{tx("p", "typo.lead", "lead")}</header>
  <div class="specimens">
    <article class="specimen">
      <p class="spec-aa f-italiana" aria-hidden="true">Aa</p>
      <h3 class="h3">Italiana</h3>
      {tx("p", "typo.italiana_role", "spec-role")}
      <p class="spec-chars f-italiana">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>0123456789 ÄÖÜ äöü</p>
      {tx("p", "typo.italiana_note", "note")}
    </article>
    <article class="specimen">
      <p class="spec-aa f-dm" aria-hidden="true">Aa</p>
      <h3 class="h3">DM Sans</h3>
      {tx("p", "typo.dmsans_role", "spec-role")}
      <p class="spec-chars f-dm">ABCDEFGHIJKLMNOPQRSTUVWXYZ<br>abcdefghijklmnopqrstuvwxyz<br>0123456789 ÄÖÜ äöü čćšžđ CHF 120.–</p>
      {tx("p", "typo.dmsans_note", "note")}
    </article>
  </div>
  {tx("h3", "typo.hier_title", "h3 sub")}
  <ol class="hier">{rows}</ol>
  {tx("h3", "typo.print_title", "h3 sub")}
  {tx("p", "typo.print_text")}
  {tx("h3", "typo.files_title", "h3 sub")}
  <p><a class="btn btn-quiet" href="assets/schriften/aurelia-beauty-schriften.zip" download>{ICON_DL}<span data-i18n="typo.zip">{e(g("typo.zip"))}</span><span class="btn-meta">{size_fmt((ASSETS / "schriften/aurelia-beauty-schriften.zip").stat().st_size)}</span></a></p>
  {tx("p", "typo.license", "note")}
  <details class="more">
    <summary>{tx("span", "typo.code_title")}</summary>
    {tx("p", "typo.google", "label small")}
    <div class="code"><pre id="g-link"><code>{e(GOOGLE_LINK.replace("&amp;", "&"))}</code></pre><button type="button" class="copy-btn" data-copy-target="g-link" data-i18n="meta.copy">{e(g("meta.copy"))}</button></div>
    {tx("p", "typo.css", "label small")}
    <div class="code"><pre id="css-fonts"><code>{e(css_snip)}</code></pre><button type="button" class="copy-btn" data-copy-target="css-fonts" data-i18n="meta.copy">{e(g("meta.copy"))}</button></div>
  </details>
</section>'''


def sec_bild():
    rules = "".join(f'<li>{tx("h3", f"bild.r{i}_t", "h4")}{tx("p", f"bild.r{i}")}</li>' for i in range(1, 6))
    phs = [("ph1", "r-45"), ("ph2", "r-45"), ("ph3", "r-11"), ("ph4", "r-32")]
    frames = "".join(
        f'<figure class="ph {r}"><div class="ph-box"><span class="ph-tag">FOTO</span>{tx("span", "bild." + k, "ph-brief")}</div></figure>'
        for k, r in phs)
    return f'''
<section id="bild" class="section" aria-labelledby="bild-h">
  <header class="sec-head">{tx("h2", "bild.title", "h2", ' id="bild-h"')}{tx("p", "bild.lead", "lead")}</header>
  <ul class="rules">{rules}</ul>
  {tx("p", "bild.ph_note", "note")}
  <div class="phs">{frames}</div>
</section>'''


def sec_ton():
    pr = "".join(f'<li>{tx("h3", f"ton.p{i}_t", "h4")}{tx("p", f"ton.p{i}")}</li>' for i in range(1, 5))
    ex = "".join(
        f'<tr><td lang="de" data-i18n="ton.ex{i}_de">{e(g(f"ton.ex{i}_de"))}</td><td lang="en" data-i18n="ton.ex{i}_en">{e(g(f"ton.ex{i}_en"))}</td></tr>'
        for i in range(1, 6))
    return f'''
<section id="ton" class="section" aria-labelledby="ton-h">
  <header class="sec-head">{tx("h2", "ton.title", "h2", ' id="ton-h"')}{tx("p", "ton.lead", "lead")}</header>
  <ul class="rules">{pr}</ul>
  {tx("h3", "ton.ex_title", "h3 sub")}
  <div class="table-wrap">
    <table class="table examples">
      <thead><tr><th scope="col">Deutsch</th><th scope="col">English</th></tr></thead>
      <tbody>{ex}</tbody>
    </table>
  </div>
  <div class="words">
    <div class="word-col">{tx("h3", "ton.yes_title", "h4")}{tx("p", "ton.yes", "word-list")}</div>
    <div class="word-col no">{tx("h3", "ton.no_title", "h4")}{tx("p", "ton.no", "word-list")}</div>
  </div>
</section>'''


def sec_vorlagen():
    def ig(name, key, w, h):
        return (f'<figure class="tpl"><img src="assets/vorlagen/vorschau/{name}.webp" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">'
                f'<figcaption>{tx("span", "vorlagen." + key, "tpl-name")}<span class="dl-row">'
                f'{dl(f"assets/vorlagen/instagram/{name}.svg", "SVG")} {dl(f"assets/vorlagen/instagram/{name}.png", "PNG")}</span></figcaption></figure>')
    posts = ig("instagram-post-1-ankuendigung", "post1", 540, 540) + ig("instagram-post-2-foto", "post2", 540, 540) + ig("instagram-post-3-info-dunkel", "post3", 540, 540)
    stories = ig("instagram-story-1-foto", "story1", 540, 960) + ig("instagram-story-2-termine", "story2", 540, 960) + ig("instagram-story-3-buchen-dunkel", "story3", 540, 960)
    profil = ig("instagram-profilbild-dunkel", "profil1", 540, 540) + ig("instagram-profilbild-hell", "profil2", 540, 540)
    prints = [("vk", "aurelia-beauty-visitenkarte-85x55", "card"), ("gs", "aurelia-beauty-gutschein-dl-210x99", "dl"),
              ("tk", "aurelia-beauty-terminkarte-85x55", "card"), ("tr", "aurelia-beauty-treuekarte-85x55", "card"),
              ("dk", "aurelia-beauty-dankeskarte-a6", "a6"), ("st", "aurelia-beauty-sticker-rund-50mm", "round")]
    from PIL import Image
    cards = []
    for key, stem, shape in prints:
        imgs = []
        sides = {"round": [(1, "front")], "card": [(1, "front"), (2, "back")]}.get(shape, [(1, "front"), (2, "back")])
        if key == "vk":
            sides = [(1, "front"), (2, "back"), (3, "front_alt")]
        for i, side in sides:
            p = ASSETS / f"vorlagen/vorschau/{stem}-{i}.webp"
            w, h = Image.open(p).size
            imgs.append(f'<figure class="side"><img src="assets/vorlagen/vorschau/{stem}-{i}.webp" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">'
                        f'<figcaption data-i18n="vorlagen.{side}">{e(g("vorlagen." + side))}</figcaption></figure>')
        pdf = ASSETS / f"vorlagen/druck/{stem}.pdf"
        cards.append(f'''
    <article class="print print-{shape}">
      <div class="print-imgs">{"".join(imgs)}</div>
      <div class="print-meta">
        {tx("h4", "vorlagen." + key, "h4")}
        {tx("p", "vorlagen." + key + "_f", "muted")}
        <a class="btn btn-quiet" href="assets/vorlagen/druck/{stem}.pdf" download>{ICON_DL}<span>PDF</span><span class="btn-meta">{size_fmt(pdf.stat().st_size)}</span></a>
      </div>
    </article>''')
    return f'''
<section id="vorlagen" class="section" aria-labelledby="vorlagen-h">
  <header class="sec-head">{tx("h2", "vorlagen.title", "h2", ' id="vorlagen-h"')}{tx("p", "vorlagen.lead", "lead")}</header>
  {tx("h3", "vorlagen.ig_title", "h3")}
  {tx("p", "vorlagen.ig_note", "note")}
  {tx("p", "vorlagen.post", "label small")}
  <div class="tpls posts">{posts}</div>
  {tx("p", "vorlagen.story", "label small")}
  <div class="tpls stories">{stories}</div>
  {tx("p", "vorlagen.profil", "label small")}
  <div class="tpls posts profil">{profil}</div>
  {tx("h3", "vorlagen.print_title", "h3 sub")}
  {tx("p", "vorlagen.print_note", "note")}
  <div class="prints">{"".join(cards)}</div>
</section>'''


def sec_folierung():
    from PIL import Image
    glas = [("02-grosses-schaufenster", "gross", "2290 × 1090 mm", "f-gross"),
            ("01-glastuer", "tuer", "790 × 1870 mm", "f-tuer"),
            ("03-kleines-schaufenster", "klein", "1035 × 725 mm", "f-klein")]
    rows = []
    for v, vname in (("a", "a-nur-logo"), ("b", "b-logo-und-leistungen")):
        figs = []
        for key, nk, size, cls in glas:
            door = {"a": "mit-qr-code", "b": "ohne-qr-code"}[v]
            name = f"{key}-{door if key[:2] == '01' else vname if key[:2] != '03' else 'a-nur-logo'}.webp"
            nk_ = nk + ("_q" if v == "a" else "_o") if nk == "tuer" else nk
            w, h = Image.open(ASSETS / "folierung/vorschau" / name).size
            figs.append(f'<figure class="fol-glas {cls}"><img src="assets/folierung/vorschau/{name}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async">'
                        f'<figcaption>{tx("span", "folierung." + nk_, "tpl-name")} <span class="muted">{size}</span></figcaption></figure>')
        rows.append(f'{tx("h3", "folierung." + v, "h3" + (" sub" if v == "b" else ""))}<div class="fol">{"".join(figs)}</div>')
    pdf = ASSETS / "folierung/aurelia-beauty-folierung-ansicht.pdf"
    zp = ASSETS / "folierung/aurelia-beauty-folierung-druckdaten.zip"
    mats = "".join(f'<li data-i18n="folierung.m{i}">{e(g(f"folierung.m{i}"))}</li>' for i in range(1, 6))
    return f'''
<section id="folierung" class="section" aria-labelledby="folierung-h">
  <header class="sec-head">{tx("h2", "folierung.title", "h2", ' id="folierung-h"')}{tx("p", "folierung.lead", "lead")}</header>
  {tx("p", "folierung.note", "note")}
  {rows[0]}
  {rows[1]}
  {tx("p", "folierung.klein_note", "note")}
  <div class="fol-info">
    <div>
      {tx("p", "folierung.mat_title", "label small")}
      <ul class="fol-mat">{mats}</ul>
    </div>
    <div class="printpack">
      {tx("h3", "folierung.dl_title", "h3")}
      {tx("p", "folierung.dl_text")}
      <p><a class="btn" href="assets/folierung/{zp.name}" download>{ICON_DL}<span data-i18n="folierung.dl_zip">{e(g("folierung.dl_zip"))}</span><span class="btn-meta">ZIP, {size_fmt(zp.stat().st_size)}</span></a></p>
      <p><a class="btn btn-quiet" href="assets/folierung/{pdf.name}" download>{ICON_DL}<span data-i18n="folierung.dl_pdf">{e(g("folierung.dl_pdf"))}</span><span class="btn-meta">PDF, {size_fmt(pdf.stat().st_size)}</span></a></p>
    </div>
  </div>
</section>'''


def sec_regeln():
    H = "lg-h"
    S = "lg-s"
    M = "lg-m"
    pairs = [
        (f'<div class="ex t-creme">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-creme">{logo_use(H, "ex-logo stretch", "")}</div>'),
        (f'<div class="ex t-creme">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-creme">{logo_use(H, "ex-logo gold", "")}</div>'),
        (f'<div class="ex t-tief">{logo_use(H, "ex-logo on-dark", "")}</div>',
         f'<div class="ex t-creme">{logo_use(H, "ex-logo weak", "")}</div>'),
        (f'<div class="ex t-sand">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-sand">{logo_use(H, "ex-logo rotate", "")}</div>'),
        (f'<div class="ex t-creme">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-creme">{logo_use(H, "ex-logo effect", "")}</div>'),
        (f'<div class="ex t-oliv">{logo_use(H, "ex-logo on-dark", "")}</div>',
         f'<div class="ex t-busy">{logo_use(H, "ex-logo", "")}</div>'),
        (f'<div class="ex t-creme ex-col">{logo_use(S, "ex-logo s", "")}</div>',
         f'<div class="ex t-creme ex-col crowded">{logo_use(S, "ex-logo s", "")}<span class="ex-crowd" data-i18n="regeln.x_text">{e(g("regeln.x_text"))}</span></div>'),
        (f'<div class="ex t-creme">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-creme"><span class="ex-fake">AURELIA BEAUTY</span></div>'),
        (f'<div class="ex t-creme">{logo_use(H, "ex-logo", "")}</div>',
         f'<div class="ex t-creme"><span class="ex-tight">AURELIA BEAUTY</span></div>'),
        (f'<div class="ex t-beige ex-col">{logo_use(S, "ex-logo s", "")}</div>',
         f'<div class="ex t-beige ex-col"><span class="ex-stack"><span class="ex-a">AURELIA</span><span class="ex-b">BEAUTY</span><span class="ex-tag" data-i18n="regeln.x_tag">{e(g("regeln.x_tag"))}</span></span></div>'),
    ]
    items = []
    for i, (good, bad) in enumerate(pairs, 1):
        items.append(f'''
    <li class="pair">
      <figure class="pair-do">{good}<figcaption>{ICON_CHECK}<span><b data-i18n="regeln.do">{e(g("regeln.do"))}</b> <span data-i18n="regeln.r{i}_do">{e(g(f"regeln.r{i}_do"))}</span></span></figcaption></figure>
      <figure class="pair-dont">{bad}<figcaption>{ICON_CROSS}<span><b data-i18n="regeln.dont">{e(g("regeln.dont"))}</b> <span data-i18n="regeln.r{i}_dont">{e(g(f"regeln.r{i}_dont"))}</span></span></figcaption></figure>
    </li>''')
    return f'''
<section id="regeln" class="section" aria-labelledby="regeln-h">
  <header class="sec-head">{tx("h2", "regeln.title", "h2", ' id="regeln-h"')}{tx("p", "regeln.lead", "lead")}</header>
  <ol class="pairs">{"".join(items)}</ol>
</section>'''


def sec_downloads():
    z = MANIFEST["zip"]
    pz = MANIFEST["print_zip"]
    groups = {}
    for f in MANIFEST["files"]:
        groups.setdefault(f["group"], []).append(f)
    blocks = []
    head = (f'<thead><tr><th scope="col" data-i18n="downloads.file">{e(g("downloads.file"))}</th>'
            f'<th scope="col" data-i18n="downloads.format">{e(g("downloads.format"))}</th>'
            f'<th scope="col" class="num" data-i18n="downloads.size">{e(g("downloads.size"))}</th></tr></thead>')
    for gk, files in groups.items():
        rows = "".join(
            f'<tr><td><a href="{f["path"]}" download>{e(f["name"])}</a></td><td>{f["ext"]}</td><td class="num">{size_fmt(f["bytes"])}</td></tr>'
            for f in files)
        total = sum(f["bytes"] for f in files)
        blocks.append(f'''
    <details class="grp">
      <summary><span class="grp-name" data-i18n="downloads.g_{gk}">{e(g("downloads.g_" + gk))}</span><span class="grp-meta">{len(files)} <span data-i18n="downloads.files_n">{e(g("downloads.files_n"))}</span>, {size_fmt(total)}</span></summary>
      <div class="table-wrap"><table class="table files">{head}<tbody>{rows}</tbody></table></div>
    </details>''')
    return f'''
<section id="downloads" class="section" aria-labelledby="downloads-h">
  <header class="sec-head">{tx("h2", "downloads.title", "h2", ' id="downloads-h"')}{tx("p", "downloads.lead", "lead")}</header>
  <div class="printpack" id="druckpaket">
    {tx("h3", "downloads.print_title", "h3")}
    {tx("p", "downloads.print_text")}
    {tx("p", "downloads.print_list", "note")}
    <p><a class="btn" href="{pz["path"]}" download>{ICON_DL}<span data-i18n="downloads.print_btn">{e(g("downloads.print_btn"))}</span><span class="btn-meta">ZIP, {size_fmt(pz["bytes"])}</span></a></p>
  </div>
  {tx("h3", "downloads.all_title", "h3 sub")}
  <p><a class="btn btn-quiet" href="{z["path"]}" download>{ICON_DL}<span data-i18n="downloads.all">{e(g("downloads.all"))}</span><span class="btn-meta">ZIP, {size_fmt(z["bytes"])}</span></a></p>
  <div class="groups">{"".join(blocks)}</div>
</section>'''


def sec_kontakt():
    return f'''
<section id="kontakt" class="section kontakt" aria-labelledby="kontakt-h">
  <header class="sec-head">{tx("h2", "kontakt.title", "h2", ' id="kontakt-h"')}{tx("p", "kontakt.lead", "lead")}</header>
  <div class="contact">
    <div>
      {tx("p", "kontakt.agency", "label small")}
      <p class="contact-main">Fairweb, Dani</p>
      <p><a class="contact-mail" href="mailto:dani@fairweb.ch">dani@fairweb.ch</a></p>
    </div>
    <div>
      {tx("p", "kontakt.studio", "label small")}
      {tx("p", "kontakt.studio_addr", "contact-main")}
    </div>
  </div>
  <footer class="foot">
    {logo_use("lg-m", "foot-mono", "")}
    {tx("p", "kontakt.foot", "muted")}
  </footer>
</section>'''


def page():
    nav = "".join(f'<li><a href="#{k}" data-i18n="nav.{k}">{e(g("nav." + k))}</a></li>' for k in NAV)
    controls = f'''<div class="controls">
      <div class="lang" role="group" aria-label="{e(g("meta.lang_label"))}" data-i18n-attr="aria-label:meta.lang_label">
        <button type="button" data-lang="de" aria-pressed="true">DE</button><button type="button" data-lang="en" aria-pressed="false">EN</button>
      </div>
      <button type="button" class="theme-btn" aria-pressed="false" aria-label="{e(g("meta.theme_dark"))}" title="{e(g("meta.theme_dark"))}">
        <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="6.5" fill="none" stroke="currentColor" stroke-width="1.2"/><path d="M10 3.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg>
      </button>
    </div>'''
    body = "".join([sec_intro(), sec_logo(), sec_farben(), sec_typo(), sec_bild(), sec_ton(), sec_vorlagen(), sec_folierung(), sec_regeln(), sec_downloads(), sec_kontakt()])
    return f'''<!DOCTYPE html>
<html lang="de-CH" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-i18n="meta.title">{e(g("meta.title"))}</title>
<meta name="description" content="{e(g("meta.description"))}" data-i18n-attr="content:meta.description">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#FFFFFF" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#161616" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(g("meta.title"))}">
<meta property="og:description" content="{e(g("meta.description"))}">
<meta property="og:image" content="assets/favicon/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="de_CH">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon/favicon.ico" sizes="48x48">
<link rel="icon" href="assets/favicon/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/favicon/apple-touch-icon.png">
<link rel="manifest" href="assets/favicon/site.webmanifest">
<link rel="preload" href="assets/schriften/web/italiana.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/schriften/web/dmsans-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/portal.css">
<script>(function(){{try{{var q=new URLSearchParams(location.search).get('theme');var t=(q==='dark'||q==='light')?q:localStorage.getItem('aurelia-theme');if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.dataset.theme=t;}}catch(e){{}}}})();</script>
<script src="js/portal.js" defer></script>
</head>
<body>
{symbols()}
<a class="skip" href="#main" data-i18n="meta.skip">{e(g("meta.skip"))}</a>
<header class="topbar">
  <a class="topbar-logo" href="#intro">{logo_use("lg-h", "tb-logo")}</a>
  {controls}
  <button type="button" class="menu-btn" aria-expanded="false" aria-controls="sidebar"><span data-i18n="meta.menu">{e(g("meta.menu"))}</span></button>
</header>
<aside class="sidebar" id="sidebar" aria-label="{e(g("meta.nav_label"))}" data-i18n-attr="aria-label:meta.nav_label">
  <a class="side-logo" href="#intro">{logo_use("lg-s", "sb-logo")}</a>
  <nav><ol class="nav">{nav}</ol></nav>
  <p class="side-foot"><a href="mailto:dani@fairweb.ch">dani@fairweb.ch</a></p>
</aside>
<div class="scrim" hidden></div>
<main id="main" tabindex="-1">
<noscript><p class="note">{e(g("meta.noscript"))}</p></noscript>
{howto()}
{body}
</main>
<div class="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''


if __name__ == "__main__":
    (PORTAL / "index.html").write_text(page())
    print("index.html", len(page()) // 1024, "KB")

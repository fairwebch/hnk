// Browser QA: language leftovers, contrast of logos and swatches in light and dark,
// copy to clipboard (iPhone emulation), font sizes per section, overflow, JS errors.
// Run with the portal served on http://localhost:8765 :  node tools/aurelia/qa/check_browser.js
const { chromium, devices } = require('playwright');
const URL = process.env.PORTAL_URL || 'http://localhost:8765/';
const fails = [], infos = [];

function lum(rgb) {
  const c = rgb.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}
function ratio(a, b) { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
const HEX = { dunkel: [0x3A, 0x3A, 0x2E], beige: [0xDD, 0xCD, 0xB0], creme: [0xF4, 0xEF, 0xE6] };

(async () => {
  const b = await chromium.launch();
  // ------------------------------------------------ language
  for (const lang of ['en', 'de']) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
    const p = await ctx.newPage();
    const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.goto(URL + '?lang=' + lang, { waitUntil: 'networkidle' });
    await p.waitForFunction(l => document.documentElement.lang.startsWith(l), lang);
    const found = await p.evaluate(lang => {
      const skip = 'pre, code, .ex, .spec-chars, [lang], .tpl-name + *, .files td:first-child, .sw-vals, .hier-spec, svg, .contact-main, .num';
      const deRe = /\b(und|der|die|das|für|mit|nicht|ist|auf|oder|Seite|herunterladen|Druck|Farben|Vorlage|Schrift)\b|[äöüÄÖÜ]/;
      const enRe = /\b(the|and|with|for|download|colour|print|this|your)\b/i;
      const out = [];
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const n = walker.currentNode, t = n.textContent.trim();
        if (!t || !n.parentElement || n.parentElement.closest(skip) || n.parentElement.closest('script,style,noscript')) continue;
        if (getComputedStyle(n.parentElement).display === 'none') continue;
        if ((lang === 'en' && deRe.test(t)) || (lang === 'de' && enRe.test(t))) out.push(t.slice(0, 80));
      }
      document.querySelectorAll('[aria-label],[title]').forEach(el => {
        const t = (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('title') || '');
        if ((lang === 'en' && deRe.test(t)) || (lang === 'de' && enRe.test(t))) out.push('attr: ' + t.trim());
      });
      return out;
    }, lang);
    // Words that are the same in both languages or are names
    const allowed = /^(Aurelia|Nails|Lashes|Brows|PMU|Mythen|Studio|Logo|Downloads|Do's|Brand|Instagram|Post|Story|Beige|Sand|SVG|PNG|PDF|ZIP)/;
    found.filter(t => !allowed.test(t)).forEach(t => fails.push(`[${lang}] wrong language? "${t}"`));
    errs.forEach(e => fails.push(`[${lang}] js error ${e}`));
    infos.push(`${lang}: language scan done, ${found.length} hits before allow list`);
    await ctx.close();
  }
  // ------------------------------------------------ contrast, sizes, overflow per theme
  for (const theme of ['light', 'dark']) {
    const ctx = await b.newContext({ ...devices['iPhone 13'] });
    const p = await ctx.newPage();
    await p.addInitScript(t => localStorage.setItem('aurelia-theme', t), theme);
    await p.goto(URL, { waitUntil: 'networkidle' });
    const data = await p.evaluate(() => {
      const rgb = s => (s.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
      const bodyBg = rgb(getComputedStyle(document.body).backgroundColor);
      const tiles = [...document.querySelectorAll('.logo-tile')].map(f => ({
        src: f.querySelector('img').getAttribute('src'),
        bg: rgb(getComputedStyle(f.querySelector('.tile')).backgroundColor),
        border: rgb(getComputedStyle(f.querySelector('.tile')).borderTopColor),
      }));
      const chips = [...document.querySelectorAll('.swatch .chip')].map(c => ({
        bg: rgb(getComputedStyle(c).backgroundColor), border: rgb(getComputedStyle(c).borderTopColor),
      }));
      const inks = ['.side-logo', '.topbar-logo', '.intro-panel'].map(s => {
        const el = document.querySelector(s); if (!el) return null;
        let bg = getComputedStyle(el).backgroundColor;
        if (bg === 'rgba(0, 0, 0, 0)') bg = getComputedStyle(document.body).backgroundColor;
        return { s, fg: rgb(getComputedStyle(el).color), bg: rgb(bg) };
      }).filter(Boolean);
      const sizes = {};
      document.querySelectorAll('main .section').forEach(sec => {
        const set = new Set();
        const w = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT);
        while (w.nextNode()) {
          const el = w.currentNode.parentElement;
          if (!w.currentNode.textContent.trim() || el.closest('.hier, .specimen, .ex, svg, pre, .spec-chars')) continue;
          if (getComputedStyle(el).display === 'none') continue;
          set.add(Math.round(parseFloat(getComputedStyle(el).fontSize)));
        }
        sizes[sec.id] = [...set].sort((a, b) => b - a);
      });
      return { bodyBg, tiles, chips, inks, sizes, overflow: document.documentElement.scrollWidth > innerWidth };
    });
    for (const t of data.tiles) {
      const col = Object.keys(HEX).find(k => t.src.includes('-' + k + '.'));
      const r = ratio(HEX[col], t.bg);
      if (r < 3) fails.push(`[${theme}] logo ${t.src} on tile: ${r.toFixed(2)}:1`);
    }
    infos.push(`[${theme}] ${data.tiles.length} logo tiles checked (min 3:1)`);
    data.chips.forEach((c, i) => {
      const own = ratio(c.bg, data.bodyBg), edge = ratio(c.border, data.bodyBg);
      if (own < 3 && edge < 3) fails.push(`[${theme}] swatch ${i + 1}: chip ${own.toFixed(2)}, border ${edge.toFixed(2)} vs page`);
    });
    data.inks.forEach(x => { const r = ratio(x.fg, x.bg); if (r < 4.5) fails.push(`[${theme}] ${x.s} logo ${r.toFixed(2)}:1`); });
    for (const [id, s] of Object.entries(data.sizes)) {
      if (id !== 'typo' && s.length > 4) fails.push(`[${theme}] section ${id}: ${s.length} font sizes ${s.join('/')}`);
      if (theme === 'light') infos.push(`sizes ${id}: ${s.join('/')}`);
    }
    if (data.overflow) fails.push(`[${theme}] horizontal overflow on iPhone`);
    await ctx.close();
  }
  // ------------------------------------------------ copy on iPhone emulation
  {
    const ctx = await b.newContext({ ...devices['iPhone 13'], permissions: ['clipboard-read', 'clipboard-write'] });
    const p = await ctx.newPage();
    await p.goto(URL, { waitUntil: 'networkidle' });
    const btn = p.locator('.copy-hex').first();
    await btn.scrollIntoViewIfNeeded();
    await btn.tap();
    const clip = await p.evaluate(() => navigator.clipboard.readText());
    const toast = await p.locator('.toast').textContent();
    if (clip !== '#F4EFE6') fails.push(`copy (Clipboard API): got "${clip}"`);
    infos.push(`copy Clipboard API: "${clip}", toast "${toast}"`);
    // fallback path, as in older iOS Safari without navigator.clipboard
    await p.evaluate(() => { Object.defineProperty(navigator, 'clipboard', { value: undefined, configurable: true }); });
    const btn2 = p.locator('.copy-hex').nth(2);
    await btn2.tap();
    await p.waitForTimeout(100);
    const toast2 = await p.locator('.toast').textContent();
    if (!/#DDCDB0/.test(toast2)) fails.push(`copy fallback: toast "${toast2}"`);
    infos.push(`copy fallback (execCommand): toast "${toast2}"`);
    await ctx.close();
  }
  await b.close();
  infos.forEach(i => console.log('  info', i));
  fails.forEach(f => console.log('  FAIL', f));
  console.log(fails.length ? `${fails.length} problems` : 'all browser checks passed');
  process.exit(fails.length ? 1 : 0);
})();

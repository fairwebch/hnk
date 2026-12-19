# Aurelia Beauty: Generator für das Brand Portal

Erzeugt alle Dateien in `aurelia-brand-portal/assets/` und die `index.html`.
Das Portal selbst braucht keinen Build, diese Skripte nur, wenn Assets neu entstehen sollen.

```
pip install fonttools brotli cairosvg pillow reportlab pypdfium2 svglib
cp tools/aurelia/fonts/*.ttf ~/.fonts/ && fc-cache -f
python3 tools/aurelia/build_assets.py
python3 tools/aurelia/build_html.py
```

- `brandlib.py` Logo-Geometrie, Text in Pfade (fontTools), Farben
- `build_assets.py` Logos, Favicons, OG, Farben (ASE/CSS/JSON/TXT), Schriften, Instagram, Mockups
- `build_print.py` Druck-PDF (CMYK, 3 mm Beschnitt)
- `build_index.py` manifest.json, ZIP, js/offline-data.js
- `build_html.py` index.html aus i18n.json
- `board/` QR und Eingangsbild aus dem Brand Board Paleta 2 (Quelle für Druck und Mockup)
- `screenshots/` Kontrollbilder hell/dunkel, mobil/desktop
- `qa/check_files.py` prüft Links, SVG, PDF (Format, Beschnitt, CMYK), ZIP und Schriften
- `qa/check_browser.js` prüft im Browser Sprache, Kontrast, Kopieren, Schriftgrössen und Overflow (Server auf Port 8765)

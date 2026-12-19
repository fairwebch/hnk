# Aurelia Beauty: Generator für das Brand Portal

Erzeugt alle Dateien in `aurelia-brand-portal/assets/` und die `index.html`.
Das Portal selbst braucht keinen Build, diese Skripte nur, wenn Assets neu entstehen sollen.

```
pip install fonttools brotli cairosvg pillow reportlab pypdfium2
cp tools/aurelia/fonts/*.ttf ~/.fonts/ && fc-cache -f
python3 tools/aurelia/build_assets.py
python3 tools/aurelia/build_html.py
```

- `brandlib.py` Logo-Geometrie, Text in Pfade (fontTools), Farben
- `build_assets.py` Logos, Favicons, OG, Farben (ASE/CSS/JSON/TXT), Schriften, Instagram, Mockups
- `build_print.py` Druck-PDF (CMYK, 3 mm Beschnitt)
- `build_index.py` manifest.json, ZIP, js/offline-data.js
- `build_html.py` index.html aus i18n.json
- `screenshots/` Kontrollbilder hell/dunkel, mobil/desktop

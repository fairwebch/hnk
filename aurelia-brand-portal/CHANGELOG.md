# Changelog Brand Portal Aurelia Beauty

## Runde 3, 20. 12. 2026: Schaufenster
- Neue Sektion «Schaufenster» mit der Folierung für Glastür, grosses und kleines Schaufenster.
- Linien wie das Bild vom Eingang, Farben aus Palette 2: oben links klares Glas, sonst Milchglasfolie, unten links Olivgrau, Bögen in Beige, Logo in Tiefe.
- Variante A nur Logo, Variante B Logo und Leistungen. Natalija wählt.
- Download für die Werbetechnik: Druckdaten 1:1 in CMYK mit 10 mm Beschnitt, Weiss-Unterdruck, CutContour, lesbar und gespiegelt, SVG, Anleitung. Dazu die Ansicht als PDF.

## Runde 2, 19. 12. 2026: QA und Feinschliff

### Neu
- Aufklappbare Box «So nutzt du dieses Portal» oben, in drei Schritten: Logo, Farbe kopieren, Druckpaket. Auch auf Englisch. Bleibt zu, wenn man sie schliesst.
- Druckpaket als ein ZIP für die Druckerei: alle Druck-PDFs, Logo als PDF und SVG, Farbwerte, LIESMICH-DRUCKEREI.txt mit Formaten, Beschnitt, Papier und Kontakt.
- Logo-PDFs jetzt in CMYK (vorher RGB).
- QA-Skripte unter `tools/aurelia/qa/`: Dateien und Browser, jederzeit wiederholbar.

### Geändert
- Ansprache im ganzen Portal mit du, wie im Brand Board.
- «Paleta 2» korrigiert zu «Palette 2».
- Code für Web und Entwicklung (CSS, Google Fonts) ist eingeklappt.
- Hinweis, welches PNG für Instagram reicht.
- Logo-Kacheln und Instagram-Vorlagen in drei Spalten, die Seite ist auf dem iPhone rund 15 % kürzer.
- Maximal vier Schriftgrössen pro Abschnitt, alle Abstände auf dem 4 px Raster.
- Schriften liegen in `assets/schriften/web/`, mit `font-display: swap`.
- Farbfelder haben einen feinen Rand, damit Creme auf Creme und Tiefe auf Tiefe sichtbar bleiben.

### Behoben
- Ein englisches Bildlabel war noch deutsch.
- Kopieren auf iOS: robuster Rückfall, und wenn alles scheitert, zeigt die Meldung den Wert zum Abschreiben.

### Geprüft
- 114 Links, 9 Logo-SVGs (nur Pfade), 6 Druck-PDFs (Format, 3 mm Beschnitt, CMYK), 3 ZIPs.
- DE und EN ohne Text in der falschen Sprache.
- Kontrast von Logos und Farbfeldern in hell und dunkel.
- Lighthouse mobil: Performance 98, Accessibility 100, Best Practices 100.

## Runde 1, 19. 12. 2026
- Erste Version des Portals mit Logo, Farben, Typografie, Vorlagen, Bildsprache, Regeln, Downloads und Kontakt, DE und EN, hell und dunkel.

## 20. 12. 2026: Live auf Netlify

- Portal ist online: https://aurelia-brand-portal.netlify.app (Netlify-Projekt «aurelia-brand-portal», ohne GitHub, Upload des Ordners).
- `netlify.toml` neu: noindex-Header, Cache-Regeln, Weiterleitung der internen .md-Dateien auf die Startseite.
- Live geprüft: 122 Links, alle Downloads 200, keine JS-Fehler, X-Robots-Tag noindex aktiv.

## 20. 12. 2026: Neutraler Rahmen

- Portal-Rahmen neutral statt in Markenfarben: hell Weiss #FFFFFF mit Band #F4F4F3, dunkel #161616 mit Band #222222. Text und Linien neutral grau.
- Markenfarben nur noch im Inhalt: Farbmuster, Logo-Kacheln, Einstiegsbild (hell Beige, dunkel Tiefe), Vorlagen, Schaufenster. Logo in der Navigation bleibt Tiefe bzw. Creme.
- Grund: auf neutralem Grund wirken die Markenfarben unverfälscht, so wie es grosse Brand-Portale machen. Kontraste geprüft (Text min. 7.7:1, Linien min. 3:1).

## 20. 12. 2026: Tür mit und ohne QR-Code (Folierung Entwurf 06)

- Tür neu in zwei Varianten: Logo mit «Öffnungszeiten / Nach Vereinbarung» und «Termin online buchen», einmal mit QR-Code und aureliabeauty.ch, einmal nur mit aureliabeauty.ch.
- QR-Code 84 mm inkl. Ruhezone, Tiefe auf deckendem Weiss, Fehlerkorrektur M, führt auf https://aureliabeauty.ch. Dekodiert geprüft.
- Tür und Schaufenster frei kombinierbar. Ansicht-PDF, Druckdaten-ZIP, LIESMICH und Portal-Sektion «Schaufenster» angepasst.

## 21. 12. 2026: Terminkarte und Treuekarte

- Terminkarte Vorderseite: «AURELIA BEAUTY» ohne «IBACH».
- Treuekarte: 12 Stempelfelder statt 10, das 12. Feld «20 %» statt «GESCHENK». Vorderseite «12 BEHANDLUNGEN · 20 % RABATT», Rückseite «Jede Behandlung ein Stempel · die 12. mit 20 % Rabatt». Raster mittig über der Fusszeile.

## 21. 12. 2026: QR nur auf die Domain

- QR-Code auf Visitenkarte und Gutschein führt neu auf https://aureliabeauty.ch statt auf /termin (Entscheid Dani). Code wird im Generator erzeugt, nicht mehr aus dem Board übernommen. Dekodiert geprüft.
- Hinweis im Portal bei «Vorlagen» angepasst (DE und EN).

## 21. 12. 2026: Aufkleber und Instagram-Profilbild

- Aufkleber rund 50 mm: nur noch das Logo, mittig, ohne «IBACH».
- Neu: Instagram-Profilbild 1080 × 1080 wie der Aufkleber (Ring bei 88 % des Radius, Logo zweizeilig, 59 % Breite), dunkel und hell, je SVG und PNG, in «Vorlagen» und im ZIP «Alles herunterladen».

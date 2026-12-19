# Aurelia Beauty Brand Portal: odluke i bilješke

Stanje: 19. 12. 2026. Autor: Fairweb (Dani) uz Claude Code.

## 0. Izvor istine: Brand Board Paleta 2

Board je preuzet iz Danijevog artefakta «Aurelia Beauty Brand Board · Paleta 2» (18. 12. 2026), zajedno s `qr-termin.svg` i `ulaz-salona.jpg` (kopije u `tools/aurelia/board/`). Prva verzija portala nastala je bez njega, samo iz briefa; ovo je sada usklađeno s boardom:

- **Logo u dva reda:** AURELIA i BEAUTY **iste veličine** (prije sam BEAUTY stavio na 50 %, pogrešno). Razmak redova 1.1, podnaslov DM Sans 500 na 0.168 veličine loga, sperrung 0.3em, kao `.bc-logo` u boardu.
- **Vizitka, Gutschein, Terminkarte, Treuekarte, Dankeskarte, Aufkleber:** prenesene iz boarda 1 : 1 (raspored, cqw mjere pretvorene u mm, tekstovi). Treuekarte je nova u portalu, Dankeskarte je sada A6 položeno (148 × 105) kao u boardu.
- **Pravi podaci iz boarda:** Natalija Rajkovic, Mythen Center Schwyz, Mythencenterstrasse 18, 6438 Ibach, 076 543 21 32, aureliabeauty.ch. QR iz boarda vodi na `https://aureliabeauty.ch/termin` (provjereno dekodiranjem iz PDF-a).
- **Tamna boja za tisak Nacht #2A2B22** dolazi iz boarda (prednje strane tiskovina, tamna verzija boarda). Nije u paleti od šest boja iz briefa, zato je u portalu navedena kao posebna boja samo za tisak.
- **Du umjesto Sie:** board kaže da se klijenticama obraća s du. Tonalität, primjeri i Instagram predlošci prebačeni na du. Tekstovi za Fairweb/tiskaru (kontakt u portalu) ostaju u Sie.
- **«Logo auf Foto»** je sada vizualizacija ulaza iz boarda. Na slici je natpis još u zlatu (paleta 1), u portalu to piše ispod slike.

Razlike board ↔ brief i moje odluke:
- Board na stražnjoj strani vizitke uz web adresu ima Instagram ikonu. Stavio sam globus, jer je sadržaj web adresa, a Instagram handle još nije zauzet.
- Na Treuekarti riječ GESCHENK u boardu je 2.2cqw i ne stane u krug od 12cqw. Smanjio sam na 1.5cqw.
- Gutschein u boardu ima CSS za lukove (`.gv-arc`), ali ih HTML ne koristi. Ni ja ih nisam stavio.
- Monogram: board za avatar koristi «A» u bež krugu. Datoteke monograma ostaju samo «A», krug se dodaje u primjeni.
- Brand Book još nisam vidio; ako se razlikuje od boarda, vrijedi board.

## 1. Odluke koje sam donio sam

### Logo
- **Dva reda (zweizeilig):** prema boardu, vidi točku 0. AURELIA i BEAUTY iste veličine i 0.2em, podnaslov DM Sans 500 s 0.3em. Za tiskovine postoji i varijanta bez podnaslova (`stacked_plain` u brandlib), kao u boardu na Dankeskarti i Aufkleberu.
- **Jedan red (einzeilig):** AURELIA BEAUTY u istoj veličini, bez podnaslova (podnaslov bi na toj širini bio nečitljiv).
- **Monogram:** samo «A» iz Italiane, bez okvira i kruga, da ne izmišljamo novi znak.
- Tekst je pretvoren u krivulje s fontTools (glifovi iz Italiana-Regular.ttf i DM Sans 14pt Regular). Kerning iz GPOS-a nije primijenjen jer ga 0.2em sperrung ionako prekriva.
- SVG fajlovi su tijesno izrezani s malim rubom (¼ visine A). Prava Schutzzone je u portalu: **visina slova A** na svim stranama.
- Minimalne veličine (moja procjena za tanku Italianu): zweizeilig 25 mm / 120 px, einzeilig 35 mm / 160 px, monogram 6 mm / 24 px.
- Favicon u 16, 32 i 48 px dobiva tanki obris iste boje, inače se Italiana A raspada.

### Boje
- Omjer 4 : 3 : 2 : 1 : 1 imao je pet brojeva za šest boja. Raspodjela: Creme 4, Sand 3, Beige 2, Olivgrau 1, **Moos i Tiefe zajedno 1** (oboje su tamni tonovi za tekst i logo).
- Njemačka imena boja (Creme, Sand, Beige, Olivgrau, Moos, Tiefe) su moj prijedlog, ako board ima druga imena, zamijeniti u i18n.json.
- **CMYK** je prava konverzija iz sRGB preko ICC profila (Artifex CMYK SWOP, relativno kolorimetrijski, Pillow/LittleCMS). Profil za Europu (FOGRA39/PSO Coated v3) nije bio dostupan u sesiji, zato je vrijednost jasno označena kao **Näherungswert**. Tiskara treba potvrditi na svom papiru.
- Kontrast (WCAG 2.1, izračunato): Tiefe/Creme 10.05, Moos/Creme 6.01, Olivgrau/Creme 3.58 (samo veliki naslovi i linije), Beige/Tiefe 7.36, Olivgrau/Tiefe 2.81 (nije za tekst), Beige/Creme 1.36 (nije za tekst).
- Dark mode portala koristi jednu izvedenu površinu **#45463A** (između Tiefe i Moos) za kod blokove i foto okvire. Nije brand boja, samo UI.

### Tipografija
- **Italiana nema č, ć, š, ž, đ** (provjereno u fontu). Njemački umlauti postoje. Pravilo u portalu: imena s tim slovima pisati u DM Sans.
- Hijerarhija: H1 56 px, H2 40 px, H3 26 px (Italiana 400), Lead 20 px DM Sans 300, Text 16 px DM Sans 400, Label 12 px DM Sans 500 uppercase 0.2em.
- Portal fontove servira sam (woff2, latin + latin-ext subset), bez poziva Googleu. Brže i bez revDSG pitanja. Google Fonts link je u portalu samo kao snippet za druge.

### Tekstovi i ton
- **«du»** prema boardu (vidi točku 0).
- Švicarski njemački: bez ß, «», CHF 120.–, 09.30 Uhr. Bez Gedankenstricha, bez uskličnika, bez AI fraza (provjereno po Dani Skillu).
- Primjeri rečenica su primjeri stila, ne tvrdnje o ponudi. Konkretne činjenice (cijene, radno vrijeme, termini) su u predlošcima u [uglatim zagradama].

### Predlošci
- Instagram: 3 posta i 3 storyja. **SVG je editabilan**: tekst je pravi tekst (Italiana/DM Sans moraju biti instalirani), foto površina ima `id="foto"`, logo je u krivuljama. PNG je spreman za objavu.
- Print PDF: CMYK, 3 mm Beschnitt, TrimBox i BleedBox postavljeni, fontovi ugrađeni, logo u krivuljama. Rađeno s reportlab.
- Vizitka: prednja strana Beige s logom u dva reda, stražnja Creme s imenom, adresom, kontaktom i okvirom za QR (QR nije generiran dok nemamo pravi booking link, jer bi krivi QR otišao u tisak).
- Gutschein DL: prednja strana s poljima Für, Von, Behandlung oder Wert, Gültig bis i Beige panelom s logom; stražnja Tiefe s adresom i brojem.
- Sticker 50 mm: dvije boje, rezna kontura kao spot boja «CutContour» (magenta, overprint), kako je traže tiskare za naljepnice.
- Pregledi na portalu renderirani su iz sRGB blizanca istih PDF-ova, da boje na ekranu budu točne (CMYK PDF u pregledniku izgleda pretamno).
- Mockup «logo na fotografiji» je **placeholder površina** s natpisom, jer nemamo pravu fotografiju i ne koristimo stock.

### Portal
- Jedna stranica, lijeva lijepljiva navigacija od 1024 px, na mobitelu gumb «Menü» koji otvara istu navigaciju sa strane.
- Svi tekstovi su u **i18n.json** (DE default, EN). Njemački tekst je unaprijed upisan u index.html (radi bez JavaScripta i nema treptanja), a portal.js ga pri učitavanju ponovno puni iz i18n.json, pa izmjena u JSON-u odmah vrijedi na Vercelu.
- **Lokalno otvaranje (file://):** preglednici blokiraju fetch i fontove s diska. Zato postoji `js/offline-data.js` (automatski generirana kopija i18n.json + fontovi u base64) koji se učitava samo kad je stranica otvorena s diska. Nakon izmjene i18n.json: `python3 tools/aurelia/build_index.py` osvježi tu kopiju (za Vercel nije potrebno).
- Downloads tablica grupirana u sklopive blokove (90+ fajlova bi na mobitelu bio predug popis).
- Do's & Don'ts su vizualni: svaki par je stvarni logo (inline SVG simbol) prikazan ispravno i pogrešno.
- `noindex, nofollow` u meta tagu, u `X-Robots-Tag` headeru i u robots.txt.
- OG slika ima relativni URL (`assets/favicon/og-image.png`). Kad znamo domenu, upisati apsolutni URL u index.html (WhatsApp i iMessage to preferiraju).

### Namjerno prekršena pravila Dani Skilla
- Dani Skill na crvenoj listi ima «krem pozadina + serif». Ovdje je to sam brand (Italiana + Paleta 2), Danijeva eksplicitna uputa ima prednost.
- Faza pitanja i brief summary su preskočeni jer je brief rekao «ne pitaj me, odluči sam».

## 2. Inspiracija: što preuzimam kao princip

Izvori, pročitani 19. 12. 2026. Domene su dodane u mrežu okruženja, a Frontify portali su otvoreni u pregledniku:
- **brand.uber.com**: početna i «Logos» (biblioteka od 309 logo fajlova).
- **frontify.com/en/guide/brand-guidelines-examples** i **/brand-portals**.
- Četiri primjera s te liste: **Firefox** (brand.mozilla.com: Visual Elements, Logos i Logo Library), **Bang & Olufsen** (brand.bang-olufsen.com: Brand identity), **IBM Design Language** (ibm.com/design/language) i **Herman Miller** (brandstandards.hermanmiller.com).

### Redoslijed sekcija
- **Uber:** Home, Identity system, Creative assets, Logos, Co-marketing, Support.
- **Firefox:** Overview, Voice & Tone, Visual Elements (Logos, Mascot, Environment, Pictograms, Typography, Color, Motion, Brand in Action), Product Design. Zasebno pod «Downloads» su biblioteke (Logo, Type, Motion…).
- **Bang & Olufsen:** Brand position, Tone of voice, Visual identity (Colours, Imagery, Wordmark & Logomark, Typography, Layouts…), Applications, Downloads.
- **Herman Miller:** 21 numerirano poglavlje. Prvo vjerovanja i ton (Introduction, What we believe, Communication), zatim Identity, Color, Typography, Photography… i na kraju Applications, In use, Resources.
- **IBM:** Philosophy, Gallery, Typography, Color, 2x Grid, Logos, Iconography, Illustration, Photography…, Resources, «What's new».

**Princip koji preuzimam:** svi idu od smisla i tona prema elementima (logo, boja, tip, slika), pa prema primjeni (predlošci) i na kraju prema downloadima i kontaktu. Aurelijin redoslijed to prati. Kod Aurelije su Logo i Farben ispred Tonalität, jer su Natalija i tiskara najčešće tu zbog fajlova.

### Kako prikazuju logo varijante
- **Firefox:** varijante su opisane riječima (Primary lockup, Symbol, Single color), svaka sa svojim botunom «Download …». Schutzzone se mjeri slovom iz samog loga: «x = visina malog slova x u Firefox». Minimalna veličina je navedena odvojeno za digital (20 px) i print (3.8 mm). Za pozadine postoji fiksna lista dozvoljenih kombinacija.
- **Uber:** logo je biblioteka s filterima (Brand, Language, Color format, Orientation). Svaki fajl ima ime po shemi `Logo_Ime_Jezik_Stacked_Black` i uz njega format, dimenzije u px, datum i veličinu.
- **Preuzeto:** Schutzzone u jedinici iz loga (kod nas visina slova A), minimalna veličina odvojeno za print i ekran, svaka boja loga prikazana na podlozi na kojoj je dozvoljena, imena fajlova po shemi `aurelia-beauty-{varijanta}-{boja}`.

### Kako rade download
- **Firefox Logo Library:** na vrhu jedan ZIP «all-firefox-logos», ispod pojedinačni fajlovi s formatom, dimenzijama, datumom i veličinom. Uz fajl stoji napomena «Please review the logo guidelines before downloading».
- **Firefox Visual Elements:** download botun je direktno u sekciji pravila («Download lockups», «Download symbols»).
- **Uber:** download je u biblioteci, ne u pravilima. Dio portala je iza «Sign-in».
- **Preuzeto:** oba puta zajedno. Botuni stoje direktno ispod svake logo pločice, a Downloads ima tablicu s formatom i veličinom te jedan veliki ZIP na vrhu. Sve je bez logina, jer Aurelija nema tajnih materijala.

### Kako pišu Do's & Don'ts
- **Firefox:** samo Don'ts, mreža 4 × 2, svaka pločica je stvarni logo pogrešno upotrijebljen i **precrtan tankom dijagonalom**. Natpis je jedna kratka zapovijed: «Don't angle the logo», «Don't distort», «Don't outline», «Don't recolor», «Don't compromise contrast», «Don't retype our logo in a regular font».
- Firefox za wordmark izričito piše: «should never be recreated by simply typing it out».
- **Preuzeto:** vizualni primjeri sa stvarnim logom, kratki natpisi s glagolom, iste teme (rotacija, izobličenje, obris i efekti, druga boja, kontrast, pretipkani logo). **Promijenjeno u portalu nakon čitanja:** «Nicht so» pločice sada imaju tanku dijagonalu, da se pogrešan primjer prepozna i bez čitanja. Za razliku od Firefoxa, Aurelija prikazuje parove «So» i «Nicht so», jer Natalija i tiskara trebaju vidjeti i ispravno rješenje.

### Ostali principi
- **IBM «What's new»:** popis promjena s datumom. Preuzeto u malom: «Stand» u introu. Kod prve izmjene dodati popis promjena.
- **Herman Miller:** «guidelines are just that, a guide. Always use your best judgment». Preuzeto kao ton: pravila su kratka i objašnjavaju zašto.
- **Bang & Olufsen:** brand position i tone of voice su ispred vizuala. Za Aureliju je ton kratak (jedna sekcija), jer je publika mala.
- **Frontify (vodiči):** portal živi na URL-u i čita se na mobitelu. Ne-dizajneri moraju moći raditi iz njega. Stari izvori se ukidaju. Javno je ono što partneri trebaju.

Vizualno ništa nije preuzeto: nema Uberove crne, Firefoxove ljubičaste ni Frontify kartica. Jedina posuđena konvencija je dijagonala preko pogrešnih primjera.

## 3. Kako se assets ponovno generiraju

Skripte su izvan foldera portala, u `tools/aurelia/` (ne idu na Vercel):

```
pip install fonttools brotli cairosvg pillow reportlab pypdfium2
cp tools/aurelia/fonts/*.ttf ~/.fonts/ && fc-cache -f
python3 tools/aurelia/build_assets.py   # svi asseti + zip + manifest
python3 tools/aurelia/build_html.py     # index.html iz i18n.json
```

## 4. Provjera

- Lighthouse mobil (lokalno, bez kompresije): Performance 99, Accessibility 100, Best Practices 100. SEO 66 je namjerno, zbog noindex.
- Bez horizontalnog scrolla na 390 px, bez JS grešaka, DE/EN i light/dark testirani, kopiranje testirano, lokalno otvaranje s diska testirano.
- Screenshotovi: `tools/aurelia/screenshots/`.

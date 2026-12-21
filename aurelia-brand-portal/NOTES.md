# Aurelia Beauty Brand Portal: odluke i bilješke

Stanje: 19. 12. 2026, druga runda (QA). Autor: Fairweb (Dani) uz Claude Code.

## 0. Izvor istine: Brand Board Paleta 2

Board je preuzet iz Danijevog artefakta «Aurelia Beauty Brand Board · Paleta 2» (18. 12. 2026), zajedno s `qr-termin.svg` i `ulaz-salona.jpg` (kopije u `tools/aurelia/board/`). Prva verzija portala nastala je bez njega, samo iz briefa; ovo je sada usklađeno s boardom:

- **Logo u dva reda:** AURELIA i BEAUTY **iste veličine** (prije sam BEAUTY stavio na 50 %, pogrešno). Razmak redova 1.1, podnaslov DM Sans 500 na 0.168 veličine loga, sperrung 0.3em, kao `.bc-logo` u boardu.
- **Vizitka, Gutschein, Terminkarte, Treuekarte, Dankeskarte, Aufkleber:** prenesene iz boarda 1 : 1 (raspored, cqw mjere pretvorene u mm, tekstovi). Treuekarte je nova u portalu, Dankeskarte je sada A6 položeno (148 × 105) kao u boardu.
- **Pravi podaci iz boarda:** Natalija Rajkovic, Mythen Center Schwyz, Mythencenterstrasse 18, 6438 Ibach, 076 543 21 32, aureliabeauty.ch. QR iz boarda vodi na `https://aureliabeauty.ch/termin` (provjereno dekodiranjem iz PDF-a). **Ažurirano 21. 12. 2026:** po odluci Danija svi QR kodovi vode samo na `https://aureliabeauty.ch`; kod se generira u `build_print.py` (QR_URL).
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
- Hijerarhija za Aurelijine materijale (web, Instagram), prikazana u sekciji Typografie: H1 56 px, H2 40 px, H3 26 px (Italiana 400), Lead 20 px DM Sans 300, Text 16 px, Label 12 px DM Sans 500 uppercase 0.2em.
- **Portal sam ima najviše 4 veličine po sekciji** (runda 2): naslov sekcije (Italiana 36 do 52 px), podnaslov (Italiana 26 px), tekst 16 px, mali tekst 13 px. Lead i labeli koriste te iste veličine. Izuzetak je samo sekcija Typografie, jer pokazuje uzorke veličina.
- Svi naslovi i podnaslovi su u Italiani (i h4), nijedan drugi serif. Italiana nikad ispod 24 px na ekranu, kako kaže board.
- Portal fontove servira sam iz `assets/schriften/web/` (woff2, latin + latin-ext subset, `font-display: swap`), bez poziva Googleu ili drugom CDN-u. Google Fonts link je u portalu samo kao snippet za druge.

### Tekstovi i ton
- **«du»** prema boardu (vidi točku 0).
- Švicarski njemački: bez ß, «», CHF 120.–, 09.30 Uhr. Bez Gedankenstricha, bez uskličnika, bez AI fraza (provjereno po Dani Skillu).
- Primjeri rečenica su primjeri stila, ne tvrdnje o ponudi. Konkretne činjenice (cijene, radno vrijeme, termini) su u predlošcima u [uglatim zagradama].

### Predlošci
- Instagram: 3 posta i 3 storyja. **SVG je editabilan**: tekst je pravi tekst (Italiana/DM Sans moraju biti instalirani), foto površina ima `id="foto"`, logo je u krivuljama. PNG je spreman za objavu.
- Print PDF: CMYK, 3 mm Beschnitt, TrimBox i BleedBox postavljeni, fontovi ugrađeni, logo u krivuljama. Rađeno s reportlab.
- Vizitka, Gutschein, Terminkarte, Treuekarte, Dankeskarte i Aufkleber su preneseni iz Brand Boarda (točka 0), s QR kodom iz boarda.
- Aufkleber 50 mm: rezna kontura kao spot boja «CutContour» (magenta, overprint), kako je traže tiskare za naljepnice.
- Logo PDF-ovi su od runde 2 u **CMYK** (reportlab, krivulje), ne više RGB iz cairosvg.
- Pregledi na portalu renderirani su iz sRGB blizanca istih PDF-ova, da boje na ekranu budu točne (CMYK PDF u pregledniku izgleda pretamno).
- Mockup «logo na fotografiji» je vizualizacija ulaza iz boarda (natpis još u zlatu iz palete 1, to piše ispod slike).

### Portal
- Jedna stranica, lijeva lijepljiva navigacija od 1024 px, na mobitelu gumb «Menü» koji otvara istu navigaciju sa strane.
- Svi tekstovi su u **i18n.json** (DE default, EN). Njemački tekst je unaprijed upisan u index.html (radi bez JavaScripta i nema treptanja), a portal.js ga pri učitavanju ponovno puni iz i18n.json, pa izmjena u JSON-u odmah vrijedi na Vercelu.
- **Lokalno otvaranje (file://):** preglednici blokiraju fetch i fontove s diska. Zato postoji `js/offline-data.js` (automatski generirana kopija i18n.json + fontovi u base64) koji se učitava samo kad je stranica otvorena s diska. Nakon izmjene i18n.json: `python3 tools/aurelia/build_index.py` osvježi tu kopiju (za Vercel nije potrebno).
- Downloads: na vrhu «Für die Druckerei» s jednim ZIP-om (Druckpaket), ispod veliki ZIP i tablica grupirana u sklopive blokove.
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
pip install fonttools brotli cairosvg pillow reportlab pypdfium2 svglib
cp tools/aurelia/fonts/*.ttf ~/.fonts/ && fc-cache -f
python3 tools/aurelia/build_assets.py   # svi asseti + zip + manifest
python3 tools/aurelia/build_html.py     # index.html iz i18n.json
```

## 4. Provjera

Dvije skripte, ponovljive nakon svake izmjene (`python3 -m http.server 8765` u folderu portala):

```
python3 tools/aurelia/qa/check_files.py    # linkovi, SVG, PDF, ZIP, fontovi, eksterni izvori
node tools/aurelia/qa/check_browser.js      # jezik, kontrast, kopiranje, veličine fonta, overflow
```

Rezultat runde 2 (19. 12. 2026):
- **Fajlovi:** 114 lokalnih linkova postoje i otvaraju se. Svih 9 SVG logotipa je u krivuljama (nema `<text>`, nema fonta, nema `<style>`) i otvaraju se u pregledniku. 6 print PDF-ova: točan format, 3 mm Beschnitt na svim stranama, TrimBox i BleedBox, samo CMYK, fontovi ugrađeni. 9 logo PDF-ova: CMYK. 3 ZIP-a se raspakiraju (87, 27 i 12 fajlova).
- **Jezik:** na EN nema njemačkog teksta ni u aria-label/title atributima, na DE nema engleskog (osim imena i pojmova koji su isti u oba jezika: Logo, Studio, Nails, Lashes…). DE i EN imaju iste ključeve.
- **Kontrast:** svaki logo na svojoj pločici ima najmanje 3 : 1 u light i dark. Okvir oko svake boje ima najmanje 3 : 1 prema pozadini stranice (light: Olivgrau, dark: Sand), pa se vidi i Creme na Creme i Tiefe na Tiefe.
- **Kopiranje:** testirano u Chromiumu s iPhone 13 emulacijom: Clipboard API i rezervni put (execCommand s pravom selekcijom, kako ga traži iOS). **Pravi iOS Safari nisam mogao testirati** (u okruženju je samo Chromium). Na Vercelu ide preko HTTPS, gdje iOS Safari od 13.4 podržava Clipboard API. Ako ni to ne uspije, toast pokaže vrijednost da se kopira rukom.
- **Lighthouse mobil** (lokalno, bez kompresije, Vercel će biti brži): light DE 98 / 100 / 100, dark EN 98 / 100 / 100 (Performance, Accessibility, Best Practices). SEO 66 je namjerno, zbog noindex.
- Bez horizontalnog scrolla na 390 px, bez JS grešaka, lokalno otvaranje s diska (file://) radi s fontovima i EN prekidačem.
- Screenshotovi: `tools/aurelia/screenshots/`.

## 5. Runda 2: portal očima Natalije i tiskare

### Natalija, iPhone
Zbunjujuće:
- Nije bilo uputa odakle krenuti. **Popravljeno:** sklopiva kutija «So nutzt du dieses Portal» na vrhu, 3 koraka s linkovima. Zatvorena ostaje zatvorena (localStorage).
- Portal ju je oslovljavao sa «Sie», a board i Instagram s «du». **Popravljeno:** cijeli portal na du. Jedino LIESMICH za tiskaru je u Sie.
- «Paleta 2» je hrvatska riječ u njemačkom tekstu. **Popravljeno:** «Palette 2».
- PNG 512, 1024, 2048: koji uzeti? **Popravljeno:** napomena «Für Instagram reicht PNG 1024».
- CSS i Google Fonts kod usred stranice. **Popravljeno:** sklopljeno pod «Für Web und Entwicklung».

Fali:
- Jedan fajl za tiskaru. **Popravljeno:** Druckpaket ZIP s uputom.
- Prave fotografije (OFFEN.md).

Predugo skrolanje (iPhone 13, prije → poslije):
- Cijela stranica: 38 → oko 33 ekrana.
- Logo: 8 → 4.5 ekrana (pločice u 3 stupca).
- Typografie: 5 → 3.7 ekrana.
- Vorlagen: Instagram u 3 stupca.
- Ostaje dugo: Vorlagen i Farben. Nisam ih dalje skraćivao, jer bi trebalo sakriti print primjere ili vrijednosti boja, a to su upravo stvari koje Natalija traži. Ideja za kasnije: kartice «Instagram / Druck» umjesto jedne duge sekcije.

### Tiskara, desktop
Zbunjujuće:
- Logo PDF je bio RGB. **Popravljeno:** CMYK.
- Specifikacije su bile razbacane po sekcijama. **Popravljeno:** LIESMICH-DRUCKEREI.txt u Druckpaketu (formati, Beschnitt, boje s CMYK, papir, QR cilj, kontakt).

Fali (zabilježeno, nije popravljeno):
- PDF-ovi nisu certificirani PDF/X, a CMYK je iz SWOP profila, ne FOGRA39 / PSO Coated v3. Za lokalnu digitalnu tiskaru je to obično dovoljno. Za offset treba tiskarin profil (OFFEN.md).
- Boja Nacht #2A2B22 nije u ASE i TXT datotekama boja, jer nije dio palete od šest boja. Stoji u LIESMICH i u sekciji Farben.
- Nema Pantone vrijednosti. Board ih ne navodi, ne izmišljam ih.

### Dizajn QA po Dani Skillu
- **Grid:** sekcije maksimalno 68rem, sidebar 16.5rem, sadržaj poravnat na istu lijevu liniju, kartice bez sjena.
- **Razmaci:** svi razmaci u CSS-u su na 4 px mreži (8 px baza, 4 px pola koraka za unutarnje razmake gumba i liste). Vrijednosti tipa 0.35rem ili 0.6rem su zaokružene skriptom.
- **«AI dashboard» provjera:** najbliže tome je bila sekcija Downloads (samo tablice). Sada počinje s jasnim blokom za tiskaru, a tablice su ispod. Ostale sekcije su urednički raspored (tekst, primjer, pravilo), bez metrika, ikona u krugovima i kartica sa sjenama.


## 6. Runda 3: Schaufenster (folija za staklo)

- Izvor: slika ulaza iz boarda (`tools/aurelia/board/ulaz-salona.jpg`) i Danijeva druga slika s maslinastom plohom. Linije i plohe izmjerene sa slike i preračunate u mm (`GLAESER` u `tools/aurelia/build_folierung.py`). Mjere stakla iz GPT nacrta (790 × 1870, 2290 × 1090, 1035 × 725), na licu mjesta ih treba izmjeriti.
- Boje samo iz Palette 2: gore lijevo klar (bez folije), Milchglas, ploha dolje lijevo Olivgrau, lukovi Beige (umjesto zlata sa slike), logo Tiefe. Na slici je «BEAUTY STUDIO», ostao je pravi logo.
- Varijanta A samo logo, B logo s uslugama (vrata i veliki izlog). Mali izlog uvijek samo logo, usluge bi bile ispod 12 mm.
- Za tiskaru: Milchglas je materijal (spot «Milchglas», ne printa se), Weiss kao podloga ispod boja, CutContour 2 mm unutar stakla i uz vanjski rub luka, 10 mm Beschnitt, lesbar i gespiegelt, LIESMICH. Veliki izlog poprečno na rolu 1370 mm, bez spoja kroz logo.
- Generator: `python3 tools/aurelia/build_folierung.py --portal` (piše u `tools/aurelia/folierung/` i `assets/folierung/`). `build_assets.py` ga poziva sam.

## 7. Hosting: Netlify

- Entscheid Dani, 20. 12. 2026: Netlify statt Vercel, ohne GitHub-Anbindung.
- Projekt «aurelia-brand-portal», URL https://aurelia-brand-portal.netlify.app, Zugang offen (kein Passwort, kein Team-Login), noindex per Header und Meta.
- Neuer Deploy: Ordner `aurelia-brand-portal` erneut hochladen (Netlify MCP deploy-site oder Drag and Drop unter app.netlify.com, Projekt, Deploys).
- `vercel.json` und `.vercelignore` bleiben liegen, stören Netlify nicht.

## 8. Runde 4: neutraler Rahmen

- Entscheid Dani, 20. 12. 2026: Hybrid. UI neutral, Marke nur im Inhalt. Tokens in `css/portal.css` (`--bg`, `--band`, `--ink`, `--text`, `--line`, `--btn-*`, neu `--logo`). Markenfarben selbst unverändert (Palette 2).
- theme-color in `build_html.py`: #FFFFFF und #161616.

## 9. Runde 5: Tür mit Öffnungszeiten und QR-Code

- Wunsch der Kundin über Dani, 20. 12. 2026: an der Tür nur Öffnungszeiten nach Vereinbarung, Online-Termin und QR-Code. Dani: eine Variante mit, eine ohne QR.
- Texte ohne du/Sie: «ÖFFNUNGSZEITEN / Nach Vereinbarung», «TERMIN ONLINE BUCHEN», Domain aureliabeauty.ch (von Dani).
- Tür-Logo ohne Leistungen (die Tür soll nur diese Angaben tragen), Lage wie Variante A. Infoblock 70 mm unter dem Logo, Mitte X = Logo-Mitte.
- QR zeigt direkt auf die Startseite https://aureliabeauty.ch. Entscheid Dani, 20. 12. 2026: dort ist gleich der Button für den Termin, keine eigene /termin-Adresse.
- QR-Mitte liegt ca. 950 mm unter der Glasoberkante, also etwa 1 m über Boden. Vor Ort prüfen.

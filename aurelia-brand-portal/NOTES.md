# Aurelia Beauty Brand Portal: odluke i bilješke

Stanje: 19. 12. 2026. Autor: Fairweb (Dani) uz Claude Code.

## 0. Najvažnije upozorenje

Priloženi fajlovi **Brand Board Paleta 2 (index.html)** i **Brand Book** nisu stigli u radnu sesiju (nisu bili u repozitoriju ni u prilogu). Sve vrijednosti uzete su iz Danijevog briefa, koji ih eksplicitno navodi:

- Italiana (logo, naslovi), DM Sans (tekst)
- Paleta 2: #DDCDB0 primarna, #F4EFE6 i #E9E0CF pozadine, #7F7F65 akcent, #595C49 tekst, #3A3A2E tamno
- Logo: AURELIA BEAUTY u Italiani, dva reda i jedan red, letter-spacing 0.2em, podnaslov «Nails · Lashes · Brows · PMU» u DM Sans uppercase
- Vizitka 85 × 55 mm, Gutschein DL 210 × 99 mm

Zato **razlike između boarda i booka nisu mogle biti provjerene**. Sve što je ispod označeno kao «odluka» treba usporediti s boardom čim ga imamo. Posebno: raspored elemenata na vizitki i Gutscheinu, omjer veličina u logu u dva reda, kontrast napomene iz boarda (ovdje su izračunate po WCAG-u, ne prepisane).

## 1. Odluke koje sam donio sam

### Logo
- **Dva reda (zweizeilig):** AURELIA u punoj veličini, BEAUTY na 50 %, ispod podnaslov u DM Sans Regular na 17 % visine glavnog reda. Sva tri reda imaju 0.2em sperrung, centrirano. Razmaci: 0.55 i 0.6 visine slova A.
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
- **«Sie», ne «du»**, svugdje (web, Instagram, kartice). Za elegantan studio u Švicarskoj to je sigurniji izbor. Ako Natalija na Instagramu piše «du», promijeniti u Tonalität sekciji i u predlošcima (Story 2).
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

Izvori, stanje 19. 12. 2026:
- **frontify.com/en/guide/brand-guidelines-examples** i **frontify.com/en/guide/brand-portals** sam pročitao (domene dodane u mrežu okruženja).
- **brand.uber.com** je JavaScript aplikacija na Frontifyju. HTML je prazna ljuska, a sadržaj dolazi s cdn.frontify.com i media.ffycdn.net, koji su i dalje blokirani. Ono što o Uberu znam iz pročitanog dolazi iz Frontifyjevog opisa Uberovog portala.
- Pojedinačne primjere (Bang & Olufsen, IBM, Netflix, Firefox) poznajem iz Frontifyjevih opisa na toj stranici. Same njihove stranice nisu otvorene jer su na drugim domenama.

Što sam pročitao i što preuzimam kao princip:

1. **Portal živi na URL-u, ne u PDF-u** (Frontify, «They're live where the work happens»): link koji se može spremiti, otvoriti na mobitelu usred posla, pretražiti za hex kod i poslati agenciji bez priloga. Preuzeto: jedna stranica, mobile first, jedan link za Nataliju i tiskaru.
2. **Ne-dizajneri moraju moći raditi iz njega** (Frontify kriterij «Non-designers can create from them»; B&O nudi fontove, loge i predloške za download). Preuzeto: gotovi Instagram i print predlošci, ne samo pravila.
3. **Najčešće stvari tamo gdje ljudi prvo dođu** (Frontify FAQ: «Make it the fastest way to get the job done», predlošci za najčešće zahtjeve na prvom mjestu). Preuzeto: «Alles herunterladen» u introu, download botuni odmah ispod svakog loga.
4. **Stari izvori se ukidaju** (Frontify FAQ: ako je stari logo na driveu jedan klik dalje, ljudi uzimaju drive). Preporuka za Nataliju: nakon lansiranja izbrisati stare logo fajlove s mobitela i Drivea.
5. **Javno ono što partneri trebaju, ostalo iza logina** (Frontify FAQ; Netflix: logo javan, ostali materijali na zahtjev). Za Aureliju sve je bezopasno (logo, boje, predlošci), pa je portal javan po linku i noindex, bez logina.
6. **Do's & Don'ts kao «things to avoid» uz primjere u upotrebi** (Netflix pokazuje kako logo NE koristiti; Firefox: točni kodovi boja uz do's i don'ts). Preuzeto: 10 vizualnih parova sa stvarnim logom i točni HEX/RGB/CMYK uz boje.
7. **«What's new»** (IBM ima posebnu sekciju za promjene). Preuzeto u malom: datum «Stand» u introu. Kad dođe prva izmjena, dodati kratki popis promjena.
8. **Alati za dizajnere uz pravila** (IBM: biblioteke za Sketch i Adobe). Preuzeto: ASE za Adobe, CSS varijable, editabilni SVG.
9. **Predlošci zaključavaju brand, a sadržaj ostaje slobodan** (Frontify «Templates that enable without compromising»). Preuzeto: u SVG predlošcima je logo u krivuljama (ne može se pokvariti), a tekst i foto površina su slobodni.
10. **Strukturirani sadržaj čitljiv i za AI alate** (Frontify: Uberov portal je strukturiran sadržaj koji čitaju MCP alati). Preuzeto u malom: boje i manifest postoje kao JSON (`assets/farben/…json`, `assets/manifest.json`), tekstovi su u i18n.json.

Vizualno ništa nije preuzeto: nema Uberove crne, nema Frontify kartica. Portal koristi samo Paletu 2, Italianu, DM Sans i tanke linije.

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

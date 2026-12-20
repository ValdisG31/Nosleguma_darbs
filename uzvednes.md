# Uzvedņu žurnāls

Projekts: Vakanču meklētājs (NVA dati), tīmekļa lapa un MCP serveris.
Darba periods: 2026. gada 19.–20. decembris.
Izmantotais MI: Claude Code (aģents repozitorijā) un Claude savienotājs (MCP pārbaude).

Uzvedņu teksti ir pārfrāzēti, lai saglabātu jēgu. Kods un komandas ir pilnā apjomā repozitorijā (commit vēsture).

---

## 1. Pieteikums (tēma, T1)

Svarīgākās uzvednes:
- „Ar ko sākam? Te ir kursa prasības un mans GitHub repozitorijs.” Atbilde: plāns ar termiņu, prasību sadalījumu O1–O7 un risinājuma variantiem.
- „Tēma ir septītā, vakanču meklētājs.” Atbilde: T1 melnraksts (divas tabulas, trīs MCP rīki, publicēšanas vietas).

Ko MI darīja: sagatavoja T1 melnrakstu. Lektora apstiprinājumu gaidīju; sākām darbu pēc tava apgalvojuma, ka tēma ir apstiprināta pēdējā nodarbībā.

---

## 2. Lapa un dati (lokāli)

Svarīgākās uzvednes:
- „Izveido Flask lapu ar sarakstu, skatu un formu. Dati ir CSV no data.gov.lv.” Rezultāts: `app.py`, `db.py`, `importer.py`, veidnes, CSS.
- „Pārbaudi, vai lapa darbojas, un izlabo kļūdas.” Rezultāts: testi ar Flask test client (14 pārbaudes).
- „Paraugdati ir jāiekļauj tikai vienu reizi.” Rezultāts: `seed.py`.

---

## 3. Publicēšana (Render)

Svarīgākās uzvednes:
- „Vai jāspiež +New - Web Service?” / „Kur ir Environment Variables?” Rezultāts: soļi konfigurācijai (Build, Start, env mainīgie).
- „Datubāze ir izveidota. Kā pārbaudīt tabulas?” Rezultāts: ārējais savienojums un pārbaudes komanda; sīkāk skat. 6. punktu.
- „Atvērt lapu un pārbaudīt datus.” Rezultāts: `/atjaunot` ceļš, kas ielādē CSV bez Shell piekļuves.

---

## 4. MCP serveris

Svarīgākās uzvednes:
- „Vai MCP serveris var būt Render Web Service?” Rezultāts: `mcp_server.py` ar `streamable-http`, trīs rīki.
- „Pievieno Claude kā pielāgotu savienotāju.” Rezultāts: savienotājs „Vakances” ir Connected, rīki redzami.
- „Atbilde nesakrīt ar lapu. Kas nepareizi?” Rezultāts: 3. pieprasījums, kopskaita labojums (sk. 6. punktu).

---

## 5. Automatizācija un dokumenti

Svarīgākās uzvednes:
- „Ikdienas datu atjaunošana, lai nav jādara manuāli.” Rezultāts: `.github/workflows/daily-refresh.yml` (GitHub Actions cron + `/api/refresh`).
- „Pievieno darba devēja nosaukumu no Uzņēmumu reģistra atvērtajiem datiem.” Rezultāts: UR CSV (CC0), 55 no 266 darba devējiem, kolonna un migrācija.
- „Pievieno ģeogrāfisko karti vakancei.” Rezultāts: `geo.py` (Nominatim), Leaflet karte, lazy ģeokodēšana.
- „Uzraksti tehnisko aprakstu (V5) un lietotāja pamācību (V6).” Rezultāts: `docs/TEHNISKAIS_APRAKSTS.md` ar shēmu un `docs/LIETOTAJA_PAMACIBA.md`.

---

## 6. MI kļūdas

Šeit ir kļūdas, ko MI izdarīja šajā projektā, kā tās pamanīju un kā izlaboju. Vismaz trīs ir atzīmētas kā būtiskas.

### Kļūda 1 — Meklēšana ar latviešu burtiem neatrod vakances (būtiska)
- **Kas bija nepareizi:** lapas un MCP meklēšana izmantoja `ILIKE`/`LIKE` ar `%vaicājums%`. SQLite nesaprot latviešu garumzīmes (Ā/ā), tāpēc „skolotājs” neatrada „SKOLOTĀJS”.
- **Kā pamanīju:** MCP pārbaudē ar vaicājumu „skolotājs” atbilde bija `atrasts=false`, lai gan CSV ir daudz šādu vakanču.
- **Kā izlaboju:** salīdzinājums ar `UPPER(nosaukums) LIKE UPPER(vaicājums)`. Pārbaudīts gan MCP, gan lapā (`/vakances?q=skolotājs`).

### Kļūda 2 — MCP atbildes kopskaits bija ierobežots (būtiska)
- **Kas bija nepareizi:** rīks atgrieza `skaits = len(rows)`, un `limit` ir ierobežots līdz 50. Claude nevarēja zināt kopējo skaitu un to izrēķināja pats: „skolotājs” lapā 124, Claude 129.
- **Kā pamanīju:** lietotājs salīdzināja lapu ar Claude T2 pārbaudē.
- **Kā izlaboju:** atbildē ir `kopa_atrasts` (visu atbilstošo skaits) un `atgriezti` (redzamais). Lapā rāda kopskaitu, saglabātās vakances arī. Commit `6988e35`.

### Kļūda 3 — Mans apgalvojums par commit skaitu bija nepareizs (būtiska)
- **Kas bija nepareizi:** apgalvoju, ka GitHub repozitorijā ir 8 commit. Iekļāvu commit „Sākums”, kas atrodas vecākajā repozitorijā `C:\MI_kursi`, nevis `Nosleguma_darbs`.
- **Kā pamanīju:** `git rev-list --count origin/main` parādīja 7.
- **Kā izlaboju:** paziņoju lietotājam, ka trūkst vismaz viena commit O6 prasībai. Labojums vēl jāveic (plānots: `render.yaml` vai papildu dokumenti).

### Kļūda 4 — Sēklas skripts pievienoja ierakstus divreiz (vidēja)
- **Kas bija nepareizi:** `seed.py` palaists divreiz pievienoja 30 saglabātās vakances. Skripts pārbaudīja tikai jau saglabātās vakances, nevis kopskaitu.
- **Kā pamanīju:** datubāzes pārbaudē `saglabatas_vakances: 30`, lai gan vajag 15.
- **Kā izlaboju:** pirms palaišanas pārbauda kopskaitu un izlaiž, ja ir vismaz 15 ieraksti. Pēc tam DB atjaunota no nulles.

### Kļūda 5 — MCP bibliotēkas versija (vidēja)
- **Kas bija nepareizi:** `pip install mcp` uzstādīja versiju 2.x, kur `FastMCP` ir pārdēvēts. Serveris nestartēja.
- **Kā pamanīju:** `ModuleNotFoundError` palaižot `mcp_server.py`.
- **Kā izlaboju:** `requirements.txt` ierakstīts `mcp>=1.2,<2`.

### Kļūda 6 — Tukšs `DATABASE_URL` apturēja lietotni (vidēja)
- **Kas bija nepareizi:** `.env` ar tukšu rindu `DATABASE_URL=` lika `db.py` mēģināt parsēt tukšu adresi, un lietotne nestartēja.
- **Kā pamanīju:** testā ar `import app` parādījās `ArgumentError`.
- **Kā izlaboju:** `os.environ.get("DATABASE_URL") or _DEFAULT_DB` (commit `086b2ff`).

### Kļūda 7 — Ģeokodēšana nesaņēma adreses ar pilsētu un novadu (zema)
- **Kas bija nepareizi:** pilna adrese „Gaujas iela 16, Ādaži, Ādažu nov.” Nominatim nedeva rezultātu, jo novada daļa traucēja.
- **Kā pamanīju:** testā `None` rezultāts.
- **Kā izlaboju:** rezerves variants ar pilsētas nosaukumu, un lapā norādīts precizitātes līmenis (`apvidus`). Commit `3470ece`.

### Kļūda 8 — Shēmā trūka ieejošās plūsmas (zema)
- **Kas bija nepareizi:** diagrammā bija tikai izejošās līnijas no GitHub, bet nebija izstrādātāja push.
- **Kā pamanīju:** lietotājs salīdzināja shēmu ar to, ko faktiski dara.
- **Kā izlaboju:** pievienots mezgls „Izstrādātājs” un līnija `git push` (commit `b389fac`).

---

## 7. Ierobežojumi, ko MI nepārbaudīja

- Meklēšanas josla pielipusi datorā un telefonā: CSS pārbaudīts tikai ar kodu un HTTP atbildi, nevis pārlūkā. Lietotājs apstiprināja, ka datorā darbojas.
- Atsauce uz GitHub Actions 60 dienu izslēgšanu ir no vispārējām zināšanām, nevis pārbaudīta.
- Nominatim un OpenStreetMap politikas ir ievērotas, bet to pārbaudei nav veikta papildu analīze.

# Tehniskais apraksts: Vakanču meklētājs

Tīmekļa lapa un MCP serveris ar vienu un to pašu datubāzi. Cilvēks vakances redz lapā, Claude tās nolasa caur MCP savienotāju. Dati: NVA atvērtie dati (data.gov.lv).

## 1. Uzbūves shēma

```mermaid
flowchart LR
  subgraph Lietotaji["Lietotāji"]
    P["Pārlūks (dators, telefons)"]
    C["Claude (claude.ai)"]
  end

  Dev["Izstrādātājs (dators)<br/>kods un MI aģents<br/>git commit + git push"]

  subgraph GitHub["GitHub: ValdisG31/Nosleguma_darbs"]
    R["Kods (zars main)"]
    GA["GitHub Actions<br/>ikdienas cron 03:15 UTC"]
  end

  subgraph Render["Render (Frankfurt)"]
    W["vakances-web<br/>Flask + gunicorn<br/>lapa, /api/refresh"]
    M["vakances-mcp<br/>FastMCP, /mcp<br/>3 tikai lasāmi rīki"]
    DB[("vakances-db<br/>PostgreSQL<br/>vakances, saglabatas_vakances")]
  end

  subgraph Ext["Ārējie avoti"]
    NVA["data.gov.lv<br/>NVA vakances CSV"]
    OSM["OpenStreetMap<br/>Nominatim + karšu flīzes"]
  end

  UR["data.gov.lv<br/>UR register.csv (CC0)"]

  Dev -- "git push (kods)" --> R
  R -- "push: automātiskā izvietošana" --> W
  R -- "push: automātiskā izvietošana" --> M
  GA -- "POST /api/refresh<br/>X-Refresh-Token" --> W
  P -- "HTTPS" --> W
  C -- "savienotājs 'Vakances'<br/>/mcp" --> M
  W -- "SQL" --> DB
  M -- "SQL (tikai lasīšana)" --> DB
  W -- "lejupielāde atjaunošanai" --> NVA
  W -- "ģeokodēšana, pirmajā skatīšanā" --> OSM
  P -- "karte (Leaflet)" --> OSM
  UR -. "manuāli sagatavots:<br/>data/darba_deveji_ur.csv (55)" .-> R
```

Legenda: cieta līnija ir automātisks datu vai pieprasījumu ceļš. Punktēta līnija ir vienreizējs manuāls process. Kods nonāk Render tikai caur GitHub: izstrādātājs (vai MI aģents) veic commit un push, un Render automātiski izvieto jauno versiju.

Abi servisi lieto **vienu un to pašu datubāzi**, tāpēc lapa un Claude redz vienus datus.

## 2. Komponentes

| Komponente | Tehnoloģija | Atbild par |
|---|---|---|
| `vakances-web` | Python, Flask, gunicorn | Lapa, saglabātās vakances, datu atjaunošana |
| `vakances-mcp` | Python, MCP SDK (FastMCP), streamable HTTP | Trīs tikai lasāmi rīki Claude |
| `vakances-db` | Render PostgreSQL 18 | Dati abiem servisiem |
| GitHub Actions | `daily-refresh.yml` | Ikdienas atjaunošana 03:15 UTC |
| Claude savienotājs | Pielāgots savienotājs „Vakances” | Savieno Claude ar `vakances-mcp/mcp` |

Faili: `app.py` (lapa), `mcp_server.py` (MCP), `db.py` (tabulas), `importer.py` (CSV atjaunošana), `geo.py` (ģeokodēšana), `seed.py` (paraugi).

## 3. Datubāzes tabulas

**`vakances`** — NVA vakance, viena rinda uz `Vakances_Nr`.

| Kolonna | Tips | Piezīme |
|---|---|---|
| `id` | int, PK | Iekšējais identifikators |
| `nr` | str, unikāls | `Vakances_Nr` no CSV |
| `nosaukums` | str | Vakances nosaukums |
| `registracijas_nr` | str | Darba devēja reģistrācijas numurs |
| `darba_devejs_nosaukums` | str, nullable | No UR datiem, tikai 55 darba devējiem |
| `kategorija`, `vieta`, `slodze`, `darba_laiks` | str | |
| `alga_no`, `alga_lidz`, `stundas_nedela` | float | |
| `pieteikties_lidz`, `aktualizets` | date | |
| `saite` | str | CVVP saite |
| `lat`, `lng`, `geo_precizitate`, `geo_meklets` | float / str / bool | Karte; ģeokodēšana notiek vienreiz |

**`saglabatas_vakances`** — lietotāja saglabātā vakance.

| Kolonna | Tips | Piezīme |
|---|---|---|
| `id` | int, PK | |
| `vakance_id` | int, FK → `vakances.id`, unikāls | `ON DELETE CASCADE` |
| `piezime` | text | Līdz 500 rakstzīmēm |
| `statuss` | str | `jauna`, `izskatita`, `pieteikusies`, `noraidita` |
| `saglabats` | datetime | |

Attiecība: viena vakance var būt saglabāta **ne vairāk kā vienreiz**. Ja vakance tiek dzēsta datubāzē, tās saglabātais ieraksts tiek dzēsts automātiski. Lapā vakances dzēšanas funkcijas nav; saglabātā ieraksta noņemšana neietekmē vakanci.

## 4. Lapas maršruti

| Maršruts | Metode | Ko dara |
|---|---|---|
| `/vakances` | GET | Saraksts ar meklēšanu, kategoriju, minimālo algu; rāda kopskaitu |
| `/vakances/<id>` | GET | Vakances skats, karte |
| `/vakances/<id>/saglabat` | POST | Saglabā vakanci |
| `/saglabatas` | GET | Saglabāto vakanču saraksts ar kopskaitu, filtrs pēc statusa |
| `/saglabatas/<id>/rediget` | GET, POST | Statuss un piezīme; validācija (HTTP 400) |
| `/saglabatas/<id>/dzest` | POST | Noņem no saglabātajām |
| `/atjaunot` | GET, POST | Manuāla atjaunošana ar piekļuves kodu |
| `/api/refresh` | POST | Atjaunošana ar galveni `X-Refresh-Token` (GitHub Actions) |

Datu validācija: minimālā alga nav negatīva un ir skaitlis; piezīme līdz 500 rakstzīmēm; statuss ir no derīgo sarakstā.

## 5. MCP rīki (tikai lasīšana)

| Rīks | Ievade | Izvade |
|---|---|---|
| `meklet_vakanci` | `vaicajums`, `limit` (1–50) | `kopa_atrasts` (visu atbilstošo skaits), `atgriezti`, `rezultati`. Ja nekas nav atrasts: `atrasts=false` |
| `vakances_pec_id` | `vakances_nr` | Viena vakance. Ja nav: `atrasts=false` |
| `saglabatas_vakances` | `statuss` (tukšs = visas) | Saglabātās vakances ar piezīmi un statusu. Ja nav: `atrasts=false` |

Katram rīkam ir apraksts, kas Claude palīdz izvēlēties pareizo rīku.

Savienojums Claude: Settings → Connectors → Add custom connector, adrese `https://vakances-mcp.onrender.com/mcp`, bez autentifikācijas.

## 6. Palaišana (lokāli)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -c "from importer import refresh_data; print(refresh_data())"
python seed.py
python app.py                 # lapa: http://127.0.0.1:5000
python mcp_server.py          # MCP: http://127.0.0.1:8000/mcp
```

Ja `DATABASE_URL` nav uzstādīts vai ir tukšs, lokāli tiek izmantots SQLite fails `vakances.db`.

## 7. Izvietošana (Render)

| Serviss | Tips | Starts | Vides mainīgie |
|---|---|---|---|
| `vakances-web` | Web Service, Free | `gunicorn app:app` | `DATABASE_URL`, `REFRESH_TOKEN`, `SECRET_KEY` |
| `vakances-mcp` | Web Service, Free | `python mcp_server.py` | `DATABASE_URL` |
| `vakances-db` | PostgreSQL, Free | | Internal URL abiem servisiem |

Izvietošana ir automātiska pēc push uz `main` (Auto-Deploy: On Commit).

Slepenās vērtības nav kodā un nav Git: `DATABASE_URL`, `REFRESH_TOKEN` un `SECRET_KEY` ir Render vides mainīgajos; `REFRESH_TOKEN` un `APP_URL` ir GitHub Secrets. Lokālais `.env` ir ignorēts (`.gitignore`).

## 8. Datu avoti un atjaunošana

- **NVA vakances:** `data/vakances.csv` (lokāli un Render no repozitorija) vai `DATA_CSV_URL`, ja uzstādīts. Atjaunošana ir upsert pēc `Vakances_Nr`. Vakances, kas pazudušas no CSV, **netiek dzēstas**, lai nezustu saglabātās vakances.
- **Darba devēju nosaukumi:** Uzņēmumu reģistra atvērtie dati (CC0). Mūsu 266 darba devējiem 55 ir atrasti, un to nosaukumi ir `data/darba_deveji_ur.csv`. Šis fails tiek sagatavots manuāli, nevis automātiski.
- **Karte:** adrese tiek ģeokodēta ar OpenStreetMap Nominatim pirmajā vakances skatīšanas reizē un saglabāta datubāzē.

## 9. Ierobežojumi

- Bezmaksas Render serviss pēc ~15 minūtēm bez apmeklējumiem aizmieg; pamošanās aizņem apmēram minūti. Pirms demonstrācijas atver lapu un MCP.
- Bezmaksas PostgreSQL derīgs līdz **2027. gada 18. janvārim**. Ja vērtēšana notiks vēlāk, datubāze jāpārceļ.
- Darba devēju nosaukumi: tikai 55 no 266 darba devējiem (25 % vakanču). Pārējiem lapā un MCP redzams reģistrācijas numurs. Lielākā daļa no tiem, šķiet, ir pašvaldības vai valsts iestādes, bet to neesmu pārbaudījis.
- Meklēšana lapā ir burtiska. MCP tulko vaicājumus, un tāpēc var atrast citus ierakstus nekā lapa.
- Lietotāju kontu nav: saglabātās vakances ir kopīgas visiem, kam ir lapas adrese.
- Lokālā SQLite meklēšana nesaprot latviešu burtus ar garumzīmēm ārpus ASCII; Render PostgreSQL šo problēmu neizmanto.
- Kartes karšu flīzes nāk no `tile.openstreetmap.org` un ir paredzētas mazam apjomam.
- Ieplānotās GitHub Actions darbplūsmas repozitorijā ar 60 dienu bez aktivitātes var tikt izslēgtas (ja repozitorijs ir publisks).

# Vakanču meklētājs (NVA dati)

Tīmekļa lapa un MCP serveris ar vienu un to pašu datubāzi. Cilvēks vakances redz lapā, Claude tās nolasa caur MCP.
Dati: NVA atvērtie dati (data.gov.lv, datu kopa „vakances”).

## Struktūra

| Fails | Ko dara |
|---|---|
| `app.py` | Flask lapa: saraksts ar meklēšanu un filtriem, vakances skats, saglabātās vakances, forma, datu atjaunošana |
| `mcp_server.py` | MCP serveris ar 3 tikai lasāmiem rīkiem |
| `db.py` | Datubāzes tabulas: `vakances` un `saglabatas_vakances` (ārējā atslēga ar CASCADE) |
| `importer.py` | CSV lasīšana un atjaunošana (upsert pēc `Vakances_Nr`) |
| `seed.py` | Piepilda 15 saglabātās vakances (paraugdati) |
| `data/vakances.csv` | NVA CSV (publiski dati) |
| `.github/workflows/daily-refresh.yml` | Ik dienas izsauc `/api/refresh` |

## Palaišana lokāli

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # aizpildi REFRESH_TOKEN un SECRET_KEY
python -c "from importer import refresh_data; print(refresh_data())"
python seed.py
python app.py                  # lapa: http://127.0.0.1:5000
```

MCP serveris (cits termināls):

```
python mcp_server.py           # adrese: http://127.0.0.1:8000/mcp
```

Lokāli datubāze ir `vakances.db` (SQLite). Render vidē `DATABASE_URL` norāda uz PostgreSQL.

## Lapas skati

- `/vakances` — saraksts ar meklēšanu (nosaukums vai Vakances Nr), kategoriju un minimālo algu. Ievades validācija.
- `/vakances/<id>` — vakances skats; poga „Saglabāt”.
- `/saglabatas` — saglabātās vakances, filtrs pēc statusa.
- `/saglabatas/<id>/rediget` — forma statusam un piezīmei. Serveris noraida piezīmi virs 500 rakstzīmēm un nederīgu statusu (HTTP 400).
- `/atjaunot` — manuāla datu atjaunošana (prasa piekļuves kodu).

## Datu atjaunošana

- Manuāli: lapā `/atjaunot`.
- Automātiski: GitHub Actions katru dienu izsauc `POST /api/refresh` ar galveni `X-Refresh-Token`.
  Nepieciešami GitHub Secrets: `APP_URL` (Render adrese) un `REFRESH_TOKEN` (tas pats, kas Render).
- Ja `DATA_CSV_URL` ir uzstādīts, CSV tiek lejupielādēts no tā; citādi lasa `data/vakances.csv`.
- Vakances, kas vairs nav CSV, netiek dzēstas, lai nezustu saglabātās vakances.

## MCP rīki (tikai lasīšana)

| Rīks | Ievade | Ko atgriež |
|---|---|---|
| `meklet_vakanci` | `vaicajums`, `limit` (1–50) | Vakances, kas atbilst nosaukumam vai Vakances Nr. Ja nekas nav atrasts: `atrasts=false` |
| `vakances_pec_id` | `vakances_nr` | Pilna informācija par vienu vakanci. Ja nav: `atrasts=false` |
| `saglabatas_vakances` | `statuss` (tukšs = visas) | Saglabātās vakances ar piezīmēm. Ja nav: `atrasts=false` |

Pievienošana Claude: Settings → Connectors → Add custom connector → ievieto MCP adresi `https://<mcp-serveris>/mcp`.

## Izvietošana (Render)

1. PostgreSQL: jau izveidots `vakances-db` (bezmaksas, Frankfurt). Derīgs līdz 2027. gada 18. janvārim.
2. Tīmekļa serviss `vakances-web`: Build `pip install -r requirements.txt`, Start `gunicorn app:app`.
   Vides mainīgie: `DATABASE_URL` (Internal URL), `REFRESH_TOKEN`, `SECRET_KEY`.
3. Otrs serviss `vakances-mcp`: Start `python mcp_server.py`. Vides mainīgie: `DATABASE_URL`.
4. Pēc pirmās palaišanas izpildi `python seed.py` vai atjauno datus caur `/atjaunot`.

## Ierobežojumi

- Bezmaksas Render serviss pēc 15 minūtēm bez apmeklējumiem aizmieg (mostas ~1 min). Pirms demonstrācijas atver lapu un MCP.
- Bezmaksas PostgreSQL beidzas 2027. gada 18. janvārī; ja vērtēšana notiks vēlāk, datubāze jāpārceļ.
- Lietotāju kontu nav: visi saglabātie dati ir kopīgi.
- Meklēšana „ilike” nav pilnīgi precīza visiem Unicode gadījumiem SQLite (lokāli); Render PostgreSQL šis ierobežojums nav.
- Atjaunošana neizņem vakances, kas vairs nav CSV failā.

"""CSV importēšana no data.gov.lv (NVA vakances). Lieto gan app, gan API atjaunošanai."""
import csv
import io
import os
import urllib.request
from datetime import date

from sqlalchemy import select

from db import SessionLocal, Vakance, init_db

DATA_PATH = os.environ.get(
    "DATA_CSV_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vakances.csv")
)
# Ja uzstādīts, atjaunošana lejupielādē CSV no šīs adreses; citādi lasa lokālo failu.
DATA_URL = os.environ.get("DATA_CSV_URL", "")
# Darba devēju nosaukumi no Uzņēmumu reģistra atvērtajiem datiem (CC0). Semikoli, kolonnas: regcode;nosaukums.
EMPLOYER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "darba_deveji_ur.csv")


def _load_employer_names() -> dict:
    with open(EMPLOYER_PATH, encoding="utf-8", newline="") as f:
        return {r["regcode"].strip(): r["nosaukums"].strip() for r in csv.DictReader(f, delimiter=";")}


def _text(v):
    v = (v or "").strip()
    return v or None


def _float(v):
    v = (v or "").strip()
    if not v:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _date(v):
    v = (v or "").strip()[:10]
    if not v:
        return None
    try:
        return date.fromisoformat(v)
    except ValueError:
        return None


def _read_csv_text() -> str:
    if DATA_URL:
        with urllib.request.urlopen(DATA_URL, timeout=60) as resp:
            raw = resp.read()
    else:
        with open(DATA_PATH, "rb") as f:
            raw = f.read()
    return raw.decode("utf-8-sig")  # failam ir BOM


def refresh_data() -> int:
    """Atjauno vakances no CSV (upsert pēc Vakances_Nr). Atgriež apstrādāto ierakstu skaitu.

    Vakances, kas vairs nav CSV failā, NETIEK dzēstas — citādi kaskādē izzustu saglabātās vakances.
    """
    init_db()
    reader = csv.DictReader(io.StringIO(_read_csv_text(), newline=""))
    rows = {}
    for r in reader:
        nr = _text(r.get("Vakances_Nr"))
        if nr:
            rows[nr] = r

    employers = _load_employer_names()
    with SessionLocal() as s:
        existing = {v.nr: v for v in s.scalars(select(Vakance)).all()}
        for nr, r in rows.items():
            v = existing.get(nr)
            if v is None:
                v = Vakance(nr=nr)
                s.add(v)
            v.aktualizets = _date(r.get("Aktualizacijas_datums"))
            v.registracijas_nr = _text(r.get("Iestades_registracijas_numurs"))
            v.darba_devejs_nosaukums = employers.get(v.registracijas_nr or "")
            v.nosaukums = _text(r.get("Vakances_nosaukums")) or "(bez nosaukuma)"
            v.kategorija = _text(r.get("Vakances_kategorija"))
            v.alga_no = _float(r.get("Alga_no"))
            v.alga_lidz = _float(r.get("Alga_lidz"))
            v.slodze = _text(r.get("Slodzes_tips"))
            v.darba_laiks = _text(r.get("Darba_laika_veids"))
            v.stundas_nedela = _float(r.get("Darba_stundas_nedela"))
            v.pieteikties_lidz = _date(r.get("Pieteiksanas_termins"))
            v.vieta = _text(r.get("Vieta"))
            v.saite = _text(r.get("Vakances_paplasinats_apraksts"))  # CVVP saite
        s.commit()
    return len(rows)

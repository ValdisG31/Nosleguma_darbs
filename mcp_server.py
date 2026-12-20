"""MCP serveris: trīs tikai lasāmi rīki vakanču datiem. Lieto to pašu datubāzi kā lapa."""
import os

from mcp.server.fastmcp import FastMCP
from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload

from db import STATUSI, SaglabataVakance, SessionLocal, Vakance, init_db

mcp = FastMCP("vakances", host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))


def _iso(d):
    return d.isoformat() if d else None


def _vakance(v: Vakance) -> dict:
    return {
        "vakances_nr": v.nr,
        "nosaukums": v.nosaukums,
        "darba_devejs": v.darba_devejs_nosaukums,
        "registracijas_nr": v.registracijas_nr,
        "kategorija": v.kategorija,
        "alga_no": v.alga_no,
        "alga_lidz": v.alga_lidz,
        "slodze": v.slodze,
        "darba_laiks": v.darba_laiks,
        "darba_stundas_nedela": v.stundas_nedela,
        "pieteikties_lidz": _iso(v.pieteikties_lidz),
        "vieta": v.vieta,
        "saite": v.saite,
        "aktualizets": _iso(v.aktualizets),
    }


@mcp.tool()
def meklet_vakanci(vaicajums: str, limit: int = 10) -> dict:
    """Meklē NVA vakances pēc amata nosaukuma vai tā daļas (vai pēc precīza Vakances_Nr).
    Lieto, kad lietotājs jautā par konkrētu profesiju, amatu vai vakanci.
    Atgriež kopā_atrasts (visu atbilstošo skaits) un līdz 'limit' rezultātus (1–50).
    Ja kopā_atrasts ir lielāks par atgriezti, pasaki lietotājam, ka redzama tikai daļa.
    Ja nekas nav atrasts, atgriež atrasts=false."""
    q = (vaicajums or "").strip()[:100]
    if not q:
        return {"atrasts": False, "zinojums": "Vaicājums ir tukšs."}
    limit = max(1, min(int(limit), 50))
    where = or_(func.upper(Vakance.nosaukums).like(f"%{q.upper()}%"), Vakance.nr == q)
    with SessionLocal() as s:
        kopa = s.scalar(select(func.count()).select_from(Vakance).where(where))
        if not kopa:
            return {"atrasts": False, "zinojums": f"Vakance '{q}' nav atrasta."}
        rows = s.scalars(
            select(Vakance).where(where).order_by(Vakance.aktualizets.desc(), Vakance.id).limit(limit)
        ).all()
        return {
            "atrasts": True,
            "kopa_atrasts": kopa,
            "atgriezti": len(rows),
            "rezultati": [_vakance(v) for v in rows],
        }


@mcp.tool()
def vakances_pec_id(vakances_nr: str) -> dict:
    """Atgriež pilnu informāciju par vienu vakanci pēc precīza Vakances_Nr (piem. 261214-129).
    Lieto, kad lietotājs jau zina vakances numuru vai vēlas detalizētu informāciju par konkrētu vakanci.
    Ja vakance ar šādu numuru nav atrasta, atgriež atrasts=false."""
    nr = (vakances_nr or "").strip()[:40]
    with SessionLocal() as s:
        v = s.scalars(select(Vakance).where(Vakance.nr == nr)).first()
        if v is None:
            return {"atrasts": False, "zinojums": f"Vakance ar numuru '{nr}' nav atrasta."}
        return {"atrasts": True, "vakance": _vakance(v)}


@mcp.tool()
def saglabatas_vakances(statuss: str = "") -> dict:
    """Atgriež lietotāja saglabātās vakances ar piezīmēm un statusu.
    Lieto, kad lietotājs jautā par savām saglabātajām vakancēm, to statusu vai piezīmēm.
    statuss: jauna, izskatita, pieteikusies, noraidita; tukšs = visas.
    Ja nekas nav atrasts, atgriež atrasts=false."""
    statuss = (statuss or "").strip()
    if statuss and statuss not in STATUSI:
        return {"atrasts": False,
                "zinojums": f"Nederīgs statuss. Derīgie: {', '.join(STATUSI)}."}
    with SessionLocal() as s:
        stmt = (
            select(SaglabataVakance)
            .options(joinedload(SaglabataVakance.vakance))
            .order_by(SaglabataVakance.saglabats.desc())
        )
        if statuss:
            stmt = stmt.where(SaglabataVakance.statuss == statuss)
        items = s.scalars(stmt).unique().all()
        if not items:
            return {"atrasts": False, "zinojums": "Saglabātu vakanču nav."}
        return {
            "atrasts": True,
            "skaits": len(items),
            "rezultati": [
                {**_vakance(sv.vakance), "statuss": sv.statuss, "piezime": sv.piezime}
                for sv in items
            ],
        }


if __name__ == "__main__":
    init_db()
    mcp.run(transport="streamable-http")

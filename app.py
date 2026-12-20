"""Tīmekļa lapa: vakanču saraksts, skats, saglabātās vakances, datu atjaunošana."""
import hmac
import math
import os
from datetime import datetime, timezone

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from db import STATUSI, SaglabataVakance, SessionLocal, Vakance, init_db
from geo import geocode_vieta
from importer import refresh_data

PIEZIME_MAX = 500

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
init_db()


def _token_ok(given: str) -> bool:
    expected = os.environ.get("REFRESH_TOKEN", "")
    return bool(expected) and hmac.compare_digest(given.encode(), expected.encode())


@app.template_filter("eur")
def eur(x):
    return "—" if x is None else f"{x:.0f}"


@app.get("/")
def index():
    return redirect(url_for("vakances_saraksts"))


# ---- Vakances ----------------------------------------------------------------

@app.get("/vakances")
def vakances_saraksts():
    q = request.args.get("q", "").strip()[:100]
    kategorija = request.args.get("kategorija", "").strip()
    min_alga_raw = request.args.get("min_alga", "").strip()

    errors = []
    min_alga = None
    if min_alga_raw:
        try:
            min_alga = float(min_alga_raw)
            if not math.isfinite(min_alga) or min_alga < 0:
                raise ValueError
        except ValueError:
            errors.append("Minimālajai algai jābūt nenegatīvam skaitlim.")
            min_alga = None

    with SessionLocal() as s:
        kategorijas = s.scalars(
            select(Vakance.kategorija)
            .where(Vakance.kategorija.is_not(None))
            .distinct()
            .order_by(Vakance.kategorija)
        ).all()

        filtrs = select(Vakance)
        if q:
            filtrs = filtrs.where(or_(func.upper(Vakance.nosaukums).like(f"%{q.upper()}%"), Vakance.nr == q))
        if kategorija:
            filtrs = filtrs.where(Vakance.kategorija == kategorija)
        if min_alga is not None:
            filtrs = filtrs.where(Vakance.alga_lidz >= min_alga)
        kopa = s.scalar(select(func.count()).select_from(filtrs.subquery()))
        vakances = s.scalars(
            filtrs.order_by(Vakance.aktualizets.desc(), Vakance.id).limit(200)
        ).all()

        return render_template(
            "vakances.html",
            vakances=vakances,
            kopa=kopa,
            kategorijas=kategorijas,
            q=q,
            kategorija=kategorija,
            min_alga_raw=min_alga_raw,
            errors=errors,
        )


@app.get("/vakances/<int:vid>")
def vakance_skats(vid):
    with SessionLocal() as s:
        v = s.get(Vakance, vid)
        if v is None:
            abort(404)
        if v.vieta and not v.geo_meklets:
            # Ģeokodē vienreiz; ja serviss nav sasniedzams, mēģinās nākamajā reizē.
            try:
                res = geocode_vieta(v.vieta)
                if res:
                    v.lat, v.lng, v.geo_precizitate = res
                v.geo_meklets = True
                s.commit()
            except Exception:
                app.logger.exception("Ģeokodēšana neizdevās")
                s.rollback()
        saglabata = s.scalars(
            select(SaglabataVakance).where(SaglabataVakance.vakance_id == vid)
        ).first()
        return render_template("vakance.html", v=v, saglabata=saglabata)


@app.post("/vakances/<int:vid>/saglabat")
def saglabat(vid):
    with SessionLocal() as s:
        if s.get(Vakance, vid) is None:
            abort(404)
        existing = s.scalars(
            select(SaglabataVakance).where(SaglabataVakance.vakance_id == vid)
        ).first()
        if existing:
            flash("Šī vakance jau ir saglabāta.", "info")
            return redirect(url_for("saglabata_rediget", sid=existing.id))

        sv = SaglabataVakance(vakance_id=vid, piezime="", statuss="jauna",
                              saglabats=datetime.now(timezone.utc))
        s.add(sv)
        try:
            s.commit()
        except IntegrityError:
            s.rollback()
            flash("Šī vakance jau ir saglabāta.", "info")
            return redirect(url_for("vakance_skats", vid=vid))
        flash("Vakance saglabāta. Vari pievienot piezīmi.", "ok")
        return redirect(url_for("saglabata_rediget", sid=sv.id))


# ---- Saglabātās vakances -----------------------------------------------------

@app.get("/saglabatas")
def saglabatas_saraksts():
    statuss = request.args.get("statuss", "").strip()
    errors = []
    if statuss and statuss not in STATUSI:
        errors.append("Nederīgs statusa filtrs.")
        statuss = ""

    with SessionLocal() as s:
        stmt = (
            select(SaglabataVakance)
            .options(joinedload(SaglabataVakance.vakance))
            .order_by(SaglabataVakance.saglabats.desc())
        )
        if statuss:
            stmt = stmt.where(SaglabataVakance.statuss == statuss)
        rows = [(sv, sv.vakance) for sv in s.scalars(stmt).unique().all()]
        return render_template("saglabatas.html", rows=rows, kopa=len(rows), statuss=statuss,
                               statusi=STATUSI, errors=errors)


@app.route("/saglabatas/<int:sid>/rediget", methods=["GET", "POST"])
def saglabata_rediget(sid):
    with SessionLocal() as s:
        sv = s.get(SaglabataVakance, sid)
        if sv is None:
            abort(404)
        errors = []

        if request.method == "POST":
            piezime = request.form.get("piezime", "").strip()
            statuss = request.form.get("statuss", "")
            if len(piezime) > PIEZIME_MAX:
                errors.append(f"Piezīme nedrīkst būt garāka par {PIEZIME_MAX} rakstzīmēm "
                              f"(tagad {len(piezime)}).")
            if statuss not in STATUSI:
                errors.append("Izvēlies derīgu statusu.")
            if errors:
                return render_template("rediget.html", sv=sv, v=sv.vakance, statusi=STATUSI,
                                       errors=errors, piezime=piezime, statuss=statuss), 400

            sv.piezime = piezime
            sv.statuss = statuss
            s.commit()
            flash("Izmaiņas saglabātas.", "ok")
            return redirect(url_for("saglabatas_saraksts"))

        return render_template("rediget.html", sv=sv, v=sv.vakance, statusi=STATUSI,
                               errors=errors, piezime=sv.piezime, statuss=sv.statuss)


@app.post("/saglabatas/<int:sid>/dzest")
def saglabata_dzest(sid):
    with SessionLocal() as s:
        sv = s.get(SaglabataVakance, sid)
        if sv is None:
            abort(404)
        s.delete(sv)
        s.commit()
    flash("Vakance noņemta no saglabātajām. Pati vakance paliek sarakstā.", "ok")
    return redirect(url_for("saglabatas_saraksts"))


# ---- Datu atjaunošana --------------------------------------------------------

@app.route("/atjaunot", methods=["GET", "POST"])
def atjaunot():
    if request.method == "POST":
        if not os.environ.get("REFRESH_TOKEN"):
            flash("Atjaunošana nav konfigurēta (trūkst REFRESH_TOKEN).", "error")
        elif not _token_ok(request.form.get("token", "")):
            flash("Nepareizs piekļuves kods.", "error")
        else:
            try:
                n = refresh_data()
                flash(f"Dati atjaunoti: {n} ieraksti.", "ok")
            except Exception:
                app.logger.exception("Datu atjaunošana neizdevās")
                flash("Atjaunošana neizdevās. Skati servera žurnālu.", "error")
        return redirect(url_for("atjaunot"))
    return render_template("atjaunot.html")


@app.post("/api/refresh")
def api_refresh():
    if not _token_ok(request.headers.get("X-Refresh-Token", "")):
        return {"kluda": "Nepareizs vai trūkstošs X-Refresh-Token"}, 401
    try:
        n = refresh_data()
    except Exception:
        app.logger.exception("Datu atjaunošana neizdevās")
        return {"kluda": "Atjaunošana neizdevās"}, 500
    return {"ok": True, "ieraksti": n}


if __name__ == "__main__":
    app.run(debug=True, port=5000)

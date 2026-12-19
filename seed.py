"""Piepilda saglabātās vakances (15 ieraksti), lai abas tabulas ir aizpildītas (O2).
Palaišana: python seed.py. Idempotenti: jau saglabātās vakances izlaiž.
"""
from sqlalchemy import func, select

from db import STATUSI, SaglabataVakance, SessionLocal, Vakance, init_db

PIEZIMES = [
    "Interesē, pārbaudīt prasības pirms pieteikšanās",
    "Piemērota pieredze, jāsagatavo CV",
    "Pārbaudīt darba laiku un attālinātā darba iespēju",
    "Jautāt par algas pārskatīšanu",
    "Pieteikšanās termiņš drīz beidzas",
    "Tuvākā vieta, labs variants",
    "Vajag papildu informāciju par pienākumiem",
    "Saglabāts salīdzināšanai ar citām vakancēm",
]


def main() -> None:
    init_db()
    with SessionLocal() as s:
        existing = s.scalar(select(func.count()).select_from(SaglabataVakance))
        if existing >= 15:
            print(f"Already {existing} saved vacancies, nothing added.")
            return
        taken = set(s.scalars(select(SaglabataVakance.vakance_id)).all())
        vakances = s.scalars(select(Vakance).order_by(Vakance.id).limit(60)).all()
        added = 0
        for v in vakances:
            if added >= 15:
                break
            if v.id in taken:
                continue
            s.add(SaglabataVakance(
                vakance_id=v.id,
                piezime=PIEZIMES[added % len(PIEZIMES)],
                statuss=STATUSI[added % len(STATUSI)],
            ))
            added += 1
        s.commit()
    print(f"Added {added} saved vacancies.")


if __name__ == "__main__":
    main()

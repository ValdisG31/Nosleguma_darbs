"""Datubāzes modeļi. Lokāli SQLite, Render — PostgreSQL (vides mainīgais DATABASE_URL)."""
import os
from datetime import date, datetime, timezone

from dotenv import load_dotenv
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_DB = "sqlite:///" + os.path.join(BASE_DIR, "vakances.db").replace("\\", "/")

STATUSI = ("jauna", "izskatita", "pieteikusies", "noraidita")


def _db_url() -> str:
    url = os.environ.get("DATABASE_URL") or _DEFAULT_DB  # tukšs DATABASE_URL = lokālais SQLite
    # Render dod "postgres://" vai "postgresql://"; SQLAlchemy vajag psycopg draiveri.
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


engine = create_engine(_db_url(), future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


@event.listens_for(engine, "connect")
def _sqlite_foreign_keys(dbapi_conn, _record):
    # SQLite pēc noklusējuma neievēro ārējās atslēgas; bez tā CASCADE nedarbojas.
    if engine.dialect.name == "sqlite":
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()


class Base(DeclarativeBase):
    pass


class Vakance(Base):
    """NVA vakance no CSV faila (tabula 1)."""

    __tablename__ = "vakances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nr: Mapped[str] = mapped_column(String(40), unique=True, index=True)  # Vakances_Nr
    aktualizets: Mapped[date | None] = mapped_column(Date)
    registracijas_nr: Mapped[str | None] = mapped_column(String(40))
    darba_devejs_nosaukums: Mapped[str | None] = mapped_column(String(400))  # no UR atvērtajiem datiem
    nosaukums: Mapped[str] = mapped_column(String(300), index=True)
    kategorija: Mapped[str | None] = mapped_column(String(200), index=True)
    alga_no: Mapped[float | None] = mapped_column(Float)
    alga_lidz: Mapped[float | None] = mapped_column(Float)
    slodze: Mapped[str | None] = mapped_column(String(200))
    darba_laiks: Mapped[str | None] = mapped_column(String(200))
    stundas_nedela: Mapped[float | None] = mapped_column(Float)
    pieteikties_lidz: Mapped[date | None] = mapped_column(Date)
    vieta: Mapped[str | None] = mapped_column(String(400))
    saite: Mapped[str | None] = mapped_column(String(500))
    # Ģeogrāfiskā atrašanās (no Nominatim, saglabājas pēc pirmā skatīšanas)
    lat: Mapped[float | None] = mapped_column(Float)
    lng: Mapped[float | None] = mapped_column(Float)
    geo_precizitate: Mapped[str | None] = mapped_column(String(20))
    geo_meklets: Mapped[bool] = mapped_column(Boolean, default=False)

    saglabata: Mapped["SaglabataVakance | None"] = relationship(
        back_populates="vakance", cascade="all, delete-orphan", uselist=False
    )


class SaglabataVakance(Base):
    """Lietotāja saglabātā vakance ar piezīmi un statusu (tabula 2, atsaucas uz vakances)."""

    __tablename__ = "saglabatas_vakances"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    vakance_id: Mapped[int] = mapped_column(
        ForeignKey("vakances.id", ondelete="CASCADE"), unique=True, index=True
    )
    piezime: Mapped[str] = mapped_column(Text, default="")
    statuss: Mapped[str] = mapped_column(String(20), default="jauna")
    saglabats: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    vakance: Mapped[Vakance] = relationship(back_populates="saglabata")


def init_db() -> None:
    Base.metadata.create_all(engine)
    # Vienkārša migrācija: create_all nepievieno kolonnas esošām tabulām.
    cols = {c["name"] for c in inspect(engine).get_columns("vakances")}
    add = {
        "darba_devejs_nosaukums": "VARCHAR(400)",
        "lat": "FLOAT",
        "lng": "FLOAT",
        "geo_precizitate": "VARCHAR(20)",
        "geo_meklets": "BOOLEAN DEFAULT FALSE",
    }
    with engine.begin() as conn:
        for name, ddl in add.items():
            if name not in cols:
                conn.execute(text(f"ALTER TABLE vakances ADD COLUMN {name} {ddl}"))

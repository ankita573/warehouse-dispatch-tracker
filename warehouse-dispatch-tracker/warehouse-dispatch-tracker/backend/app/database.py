"""Database setup: SQLite engine, session factory, initialisation and seed data."""
from datetime import date, timedelta
from pathlib import Path

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# app.db lives in the backend/ folder, no matter where uvicorn is started from.
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'app.db').as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI dependency: one database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_sample_data(session: Session) -> bool:
    """Insert sample shipments (only when the table is empty).

    Dates are relative to today so the demo always shows delayed,
    due-today and future shipments. Returns True if rows were inserted.
    """
    from app.models import Shipment

    if session.scalar(select(func.count(Shipment.id))) > 0:
        return False

    today = date.today()
    samples = [
        ("SHP-2026-001", today - timedelta(days=5), "Pending"),     # delayed
        ("SHP-2026-002", today - timedelta(days=2), "Pending"),     # delayed
        ("SHP-2026-003", today, "Pending"),                         # due today
        ("SHP-2026-004", today + timedelta(days=3), "Pending"),     # future
        ("SHP-2026-005", today - timedelta(days=1), "Dispatched"),  # not delayed
        ("SHP-2026-006", today - timedelta(days=4), "Delivered"),   # completed
        ("SHP-2026-007", today + timedelta(days=1), "Dispatched"),
    ]
    session.add_all(
        Shipment(shipment_number=n, dispatch_date=d, status=s) for n, d, s in samples
    )
    session.commit()
    return True


def init_db(bind=None) -> None:
    """Create the shipments table and insert sample data if it is empty."""
    from app import models  # noqa: F401  (registers the table on Base)

    bind = bind or engine
    Base.metadata.create_all(bind=bind)
    with sessionmaker(bind=bind)() as session:
        seed_sample_data(session)

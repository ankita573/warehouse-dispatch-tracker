from datetime import date, timedelta

from sqlalchemy import inspect, select
from sqlalchemy.exc import OperationalError

from app.database import get_db, init_db, seed_sample_data
from app.main import app
from app.models import Shipment


def add_shipment(session, number, due, status="Pending"):
    s = Shipment(shipment_number=number, dispatch_date=due, status=status)
    session.add(s)
    session.commit()
    return s


# ---------- database ----------
def test_database_initialization_creates_table_and_five_samples(engine):
    init_db(bind=engine)
    inspector = inspect(engine)
    assert inspector.get_table_names() == ["shipments"]
    columns = {c["name"] for c in inspector.get_columns("shipments")}
    assert columns == {"id", "shipment_number", "dispatch_date", "status"}


def test_seed_inserts_at_least_five_and_is_not_repeated(engine, db_session):
    assert seed_sample_data(db_session) is True
    count = len(db_session.scalars(select(Shipment)).all())
    assert count >= 5
    assert seed_sample_data(db_session) is False  # second run adds nothing
    assert len(db_session.scalars(select(Shipment)).all()) == count


# ---------- GET /api/shipments ----------
def test_get_shipments_returns_all_with_delay_fields(client, db_session):
    seed_sample_data(db_session)
    res = client.get("/api/shipments")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 5
    for item in data:
        assert {"id", "shipment_number", "dispatch_date", "status",
                "delay_status", "is_delayed", "days_delayed", "delay_message"} <= item.keys()
    assert any(i["delay_status"] == "DELAYED" for i in data)


def test_get_shipments_empty_database_returns_empty_list(client):
    res = client.get("/api/shipments")
    assert res.status_code == 200
    assert res.json() == []


def test_get_shipments_database_error_returns_500(client):
    class BrokenSession:
        def scalars(self, *a, **k):
            raise OperationalError("SELECT", {}, Exception("db down"))

    app.dependency_overrides[get_db] = lambda: BrokenSession()
    res = client.get("/api/shipments")
    assert res.status_code == 500
    assert "Database error" in res.json()["detail"]


def test_delay_is_calculated_not_stored(client, db_session):
    s = add_shipment(db_session, "SHP-X", date.today() - timedelta(days=3))
    item = client.get("/api/shipments").json()[0]
    assert item["delay_status"] == "DELAYED"
    assert item["days_delayed"] == 3
    db_session.refresh(s)
    assert s.status == "Pending"  # DB value is never changed to DELAYED


# ---------- POST /api/status-update ----------
def test_update_status_success_saves_to_database(client, db_session):
    s = add_shipment(db_session, "SHP-1", date.today() - timedelta(days=2))
    res = client.post("/api/status-update", json={"id": s.id, "status": "Dispatched"})
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True
    assert body["shipment"]["status"] == "Dispatched"
    assert body["shipment"]["is_delayed"] is False
    db_session.refresh(s)
    assert s.status == "Dispatched"


def test_update_status_invalid_id_returns_422(client):
    for bad_id in (0, -5, "abc", None):
        res = client.post("/api/status-update", json={"id": bad_id, "status": "Delivered"})
        assert res.status_code == 422


def test_update_status_missing_fields_returns_422(client):
    assert client.post("/api/status-update", json={"status": "Delivered"}).status_code == 422
    assert client.post("/api/status-update", json={"id": 1}).status_code == 422


def test_update_status_non_existing_shipment_returns_404(client):
    res = client.post("/api/status-update", json={"id": 9999, "status": "Delivered"})
    assert res.status_code == 404
    assert "not found" in res.json()["detail"]


def test_update_status_invalid_status_returns_400_and_keeps_data(client, db_session):
    s = add_shipment(db_session, "SHP-2", date.today())
    res = client.post("/api/status-update", json={"id": s.id, "status": "Lost"})
    assert res.status_code == 400
    db_session.refresh(s)
    assert s.status == "Pending"


def test_pending_today_dispatched_and_delivered_via_api(client, db_session):
    today = date.today()
    add_shipment(db_session, "A", today)                              # pending today
    add_shipment(db_session, "B", today - timedelta(days=9), "Dispatched")
    add_shipment(db_session, "C", today - timedelta(days=9), "Delivered")
    a, b, c = client.get("/api/shipments").json()
    assert (a["delay_status"], a["is_delayed"]) == ("PENDING", False)
    assert (b["delay_status"], b["is_delayed"]) == ("NOT DELAYED", False)
    assert (c["delay_status"], c["is_delayed"]) == ("COMPLETED", False)

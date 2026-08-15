import os
import sys
import tempfile

import pytest

BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.insert(0, BACKEND_DIR)


@pytest.fixture()
def client():
    """
    Spins up the app against a fresh temporary SQLite DB so tests never
    touch the real seeded database. Reimports database/app modules so the
    new DB_PATH takes effect.
    """
    import importlib

    tmp_dir = tempfile.mkdtemp()
    db_path = os.path.join(tmp_dir, "test.db")

    import database
    importlib.reload(database)
    database.DB_PATH = db_path
    database.engine = database.create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    database.SessionLocal = database.sessionmaker(bind=database.engine, autoflush=False, autocommit=False)
    database.init_db()

    import app as app_module
    importlib.reload(app_module)
    app_module.get_session = database.get_session
    app_module.init_db()

    from fastapi.testclient import TestClient
    return TestClient(app_module.app)


def test_create_and_get_entity(client):
    payload = {
        "name": "Test Gateway", "category": "Payment Gateway", "layer": "API / Gateway",
        "description": "A test gateway.", "website": "https://example.com",
        "payment_type": "Gateway", "role": "Test role", "technologies": ["REST API"],
        "apis": ["Payments API"], "auth_mechanisms": ["API key"], "regulations": [],
        "security_considerations": "None yet.", "sources": [],
    }
    res = client.post("/api/entities", json=payload)
    assert res.status_code == 200
    entity_id = res.json()["id"]

    res2 = client.get(f"/api/entities/{entity_id}")
    assert res2.status_code == 200
    assert res2.json()["name"] == "Test Gateway"


def test_create_risk_computes_dread(client):
    entity = client.post("/api/entities", json={
        "name": "Test App", "category": "Consumer Payment Application", "layer": "Payment Application",
        "description": "", "website": "", "payment_type": "", "role": "", "technologies": [], "apis": [],
        "auth_mechanisms": [], "regulations": [], "security_considerations": "", "sources": [],
    }).json()

    risk = client.post("/api/risks", json={
        "entity_id": entity["id"], "layer": "Payment Application", "component": "Mobile App",
        "stride_category": "Spoofing", "threat": "Test threat", "asset": "Account",
        "description": "desc", "damage": 8, "reproducibility": 8, "exploitability": 8,
        "affected_users": 8, "discoverability": 8, "impact": "", "existing_controls": "",
        "recommended_controls": "", "framework_mapping": [], "source": "", "confidence": "Medium",
    })
    assert risk.status_code == 200
    body = risk.json()
    assert body["dread_score"] == 8.0
    assert body["risk_level"] == "Critical"


def test_risk_requires_existing_entity(client):
    res = client.post("/api/risks", json={
        "entity_id": "does-not-exist", "layer": "X", "component": "", "stride_category": "Spoofing",
        "threat": "t", "asset": "", "description": "", "damage": 5, "reproducibility": 5,
        "exploitability": 5, "affected_users": 5, "discoverability": 5, "impact": "",
        "existing_controls": "", "recommended_controls": "", "framework_mapping": [], "source": "",
        "confidence": "Medium",
    })
    assert res.status_code == 400


def test_risk_rejects_out_of_range_dread_component(client):
    entity = client.post("/api/entities", json={
        "name": "App2", "category": "Consumer Payment Application", "layer": "Payment Application",
        "description": "", "website": "", "payment_type": "", "role": "", "technologies": [], "apis": [],
        "auth_mechanisms": [], "regulations": [], "security_considerations": "", "sources": [],
    }).json()
    res = client.post("/api/risks", json={
        "entity_id": entity["id"], "layer": "X", "component": "", "stride_category": "Spoofing",
        "threat": "t", "asset": "", "description": "", "damage": 15, "reproducibility": 5,
        "exploitability": 5, "affected_users": 5, "discoverability": 5, "impact": "",
        "existing_controls": "", "recommended_controls": "", "framework_mapping": [], "source": "",
        "confidence": "Medium",
    })
    assert res.status_code == 422  # pydantic validation error


def test_delete_entity_cascades_risks(client):
    entity = client.post("/api/entities", json={
        "name": "App3", "category": "Consumer Payment Application", "layer": "Payment Application",
        "description": "", "website": "", "payment_type": "", "role": "", "technologies": [], "apis": [],
        "auth_mechanisms": [], "regulations": [], "security_considerations": "", "sources": [],
    }).json()
    risk = client.post("/api/risks", json={
        "entity_id": entity["id"], "layer": "X", "component": "", "stride_category": "Spoofing",
        "threat": "t", "asset": "", "description": "", "damage": 5, "reproducibility": 5,
        "exploitability": 5, "affected_users": 5, "discoverability": 5, "impact": "",
        "existing_controls": "", "recommended_controls": "", "framework_mapping": [], "source": "",
        "confidence": "Medium",
    }).json()

    client.delete(f"/api/entities/{entity['id']}")
    res = client.get(f"/api/risks/{risk['id']}")
    assert res.status_code == 404


def test_dashboard_summary_with_no_data(client):
    res = client.get("/api/dashboard/summary")
    assert res.status_code == 200
    body = res.json()
    assert body["total_entities"] == 0
    assert body["total_threats"] == 0
    assert body["average_dread"] == 0


def test_risk_filtering(client):
    entity = client.post("/api/entities", json={
        "name": "FilterApp", "category": "Consumer Payment Application", "layer": "Payment Application",
        "description": "", "website": "", "payment_type": "", "role": "", "technologies": [], "apis": [],
        "auth_mechanisms": [], "regulations": [], "security_considerations": "", "sources": [],
    }).json()
    client.post("/api/risks", json={
        "entity_id": entity["id"], "layer": "Payment Application", "component": "", "stride_category": "Tampering",
        "threat": "low risk", "asset": "", "description": "", "damage": 1, "reproducibility": 1,
        "exploitability": 1, "affected_users": 1, "discoverability": 1, "impact": "",
        "existing_controls": "", "recommended_controls": "", "framework_mapping": [], "source": "",
        "confidence": "Low",
    })
    res = client.get("/api/risks", params={"risk_level": "Low"})
    assert res.status_code == 200
    assert len(res.json()) == 1
    res2 = client.get("/api/risks", params={"risk_level": "Critical"})
    assert len(res2.json()) == 0

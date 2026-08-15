import os
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db import init_db, engine
from backend.app.models.models import ActivityEvent
from sqlalchemy.orm import sessionmaker

init_db()
client = TestClient(app)


def test_health_check_returns_ok_format():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["backend"] == "connected"
    assert "ai_provider" in data
    assert "ai_status" in data


def test_real_activity_database_pipeline():
    # 1. Post real activity
    payload = {
        "domain": "github.com",
        "title": "VisionXtention Repository",
        "category": "Programming",
        "activity_type": "Coding",
        "duration_seconds": 120
    }
    response = client.post("/api/v1/activities", json=payload)
    assert response.status_code == 201
    created = response.json()
    assert created["domain"] == "github.com"
    assert created["duration_seconds"] == 120
    created_id = created["id"]

    # 2. Retrieve activity via API GET
    get_res = client.get("/api/v1/activities")
    assert get_res.status_code == 200
    activities = get_res.json()
    assert any(a["id"] == created_id for a in activities)

    # 3. Direct SQLite database inspection via SQLAlchemy session
    SessionTest = sessionmaker(bind=engine)
    db = SessionTest()
    try:
        db_record = db.query(ActivityEvent).filter(ActivityEvent.id == created_id).first()
        assert db_record is not None
        assert db_record.domain == "github.com"
        assert db_record.duration_seconds == 120
    finally:
        db.close()


def test_zero_ai_provider_mode():
    from backend.app.ai.vision import get_ai_provider
    from backend.app.config import settings

    settings.AI_PROVIDER = "none"
    provider = get_ai_provider()
    
    classification = provider.classify_activity("github.com", "Repo Title", "")
    assert classification["model"] == "none"
    assert "none" in classification["summary"].lower() or "visited" in classification["summary"].lower()

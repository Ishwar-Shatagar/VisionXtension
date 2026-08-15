import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db import init_db

init_db()
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["backend"] == "connected"
    assert "ai_provider" in data


def test_create_and_get_activity():
    payload = {
        "domain": "github.com",
        "url": "https://github.com/test/repo",
        "title": "Test Repo",
        "duration_seconds": 120
    }
    response = client.post("/api/v1/activities", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["domain"] == "github.com"
    assert data["category"] == "Programming"
    assert data["id"] is not None

    # Fetch activities list
    get_res = client.get("/api/v1/activities")
    assert get_res.status_code == 200
    activities = get_res.json()
    assert len(activities) >= 1


def test_privacy_settings_endpoint():
    res = client.get("/api/v1/privacy")
    assert res.status_code == 200
    data = res.json()
    assert "excluded_domains" in data
    assert data["privacy_mode"] is True


def test_activity_export_csv_builds_valid_content():
    from dashboard.app import build_activity_export_csv

    rows = [
        {
            "timestamp": "2026-08-15T12:00:00",
            "domain": "github.com",
            "title": "VisionXtention",
            "category": "Programming",
            "activity_type": "Coding",
            "duration_seconds": 120,
        }
    ]

    csv_text = build_activity_export_csv(rows)
    assert "timestamp,domain,title,category,activity_type,duration_seconds" in csv_text
    assert "github.com" in csv_text
    assert "VisionXtention" in csv_text

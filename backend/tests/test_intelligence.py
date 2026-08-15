import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.db import init_db

init_db()
client = TestClient(app)


def test_browser_state_endpoints():
    # 1. Post real-time browser state
    payload = {
        "total_open_tabs": 5,
        "background_tabs_count": 4,
        "window_count": 2,
        "active_tab_domain": "github.com",
        "active_tab_title": "VisionXtention Repository",
        "active_tab_url": "https://github.com/VisionXtention",
        "currently_open_domains": ["github.com", "google.com", "stackoverflow.com"]
    }
    res = client.post("/api/v1/browser/state", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["total_open_tabs"] == 5
    assert data["active_tab_domain"] == "github.com"
    assert data["window_count"] == 2

    # 2. Get real-time browser state
    get_res = client.get("/api/v1/browser/state")
    assert get_res.status_code == 200
    get_data = get_res.json()
    assert get_data["active_tab_domain"] == "github.com"
    assert len(get_data["currently_open_domains"]) == 3


def test_tab_history_intelligence_endpoint():
    # Insert dummy activity
    client.post("/api/v1/activities", json={
        "domain": "stackoverflow.com",
        "url": "https://stackoverflow.com/questions/123",
        "title": "Fix Python Bug",
        "duration_seconds": 300
    })

    res = client.get("/api/v1/intelligence/tabs")
    assert res.status_code == 200
    intel_list = res.json()
    assert len(intel_list) >= 1

    so_item = next((item for item in intel_list if item["domain"] == "stackoverflow.com"), None)
    assert so_item is not None
    assert so_item["times_opened"] >= 1
    assert "300" in str(so_item["total_duration_seconds"]) or so_item["total_duration_seconds"] >= 300


def test_live_activity_feed_endpoint():
    res = client.get("/api/v1/activities/live-feed")
    assert res.status_code == 200
    feed = res.json()
    assert isinstance(feed, list)
    if len(feed) > 0:
        assert "timestamp_str" in feed[0]
        assert "domain" in feed[0]

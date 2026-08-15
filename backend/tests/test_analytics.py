from backend.app.analytics.productivity import ProductivityEngine
from backend.app.analytics.anomaly import AnomalyEngine
from backend.app.models.models import ActivityEvent, ActivityCategory


def test_productivity_scoring():
    engine = ProductivityEngine()
    
    act1 = ActivityEvent(category=ActivityCategory.PROGRAMMING, duration_seconds=1800)
    act2 = ActivityEvent(category=ActivityCategory.ENTERTAINMENT, duration_seconds=600)
    
    result = engine.compute_score([act1, act2])
    assert "score" in result
    assert 0 <= result["score"] <= 100
    assert "Programming" in result["breakdown"]


def test_anomaly_detection():
    anomaly_engine = AnomalyEngine()
    today_stats = {"Entertainment": 7200}  # 2 hours
    baseline_stats = {"Entertainment": 1800.0}  # 30 mins average

    anomalies = anomaly_engine.detect_anomalies(today_stats, baseline_stats)
    assert len(anomalies) == 1
    assert anomalies[0]["category"] == "Entertainment"
    assert anomalies[0]["severity"] == "WARNING"

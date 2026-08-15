from backend.app.ai.mock_provider import MockAIProvider
from backend.app.models.models import ActivityCategory


def test_mock_ai_classification():
    provider = MockAIProvider()

    res1 = provider.classify_activity("github.com", "VisionXtention Repository", "")
    assert res1["category"] == ActivityCategory.PROGRAMMING
    assert res1["confidence"] > 0.5

    res2 = provider.classify_activity("coursera.org", "Data Science and Statistics Lecture", "")
    assert res2["category"] == ActivityCategory.EDUCATION

    res3 = provider.classify_activity("youtube.com", "Funny Cat Compilation", "")
    assert res3["category"] == ActivityCategory.ENTERTAINMENT


def test_mock_session_summarization():
    provider = MockAIProvider()
    activities = [
        {"domain": "github.com", "title": "Repo", "duration_seconds": 600, "category": "Programming"},
        {"domain": "stackoverflow.com", "title": "Fix bug", "duration_seconds": 300, "category": "Programming"}
    ]
    summary = provider.summarize_session(activities)
    assert "[MOCK AI Summary]" in summary
    assert "github.com" in summary

import pytest
from backend.app.ai.gemini_provider import GeminiAIProvider
from backend.app.config import settings


def test_gemini_provider_instantiation():
    provider = GeminiAIProvider()
    assert provider.model == settings.GEMINI_MODEL

    # Test classification fallback/live
    res = provider.classify_activity("github.com", "VisionXtention Repository", "")
    assert "category" in res
    assert "summary" in res

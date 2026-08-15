import io
import logging
from typing import Dict, Any
from PIL import Image
from backend.app.config import settings
from backend.app.ai.base import AIProvider
from backend.app.ai.mock_provider import MockAIProvider
from backend.app.ai.real_provider import RealAIProvider
from backend.app.ai.ocr import ocr_engine

logger = logging.getLogger(__name__)


from backend.app.ai.none_provider import NoneAIProvider
from backend.app.ai.gemini_provider import GeminiAIProvider


def get_ai_provider() -> AIProvider:
    provider_type = settings.AI_PROVIDER.lower().strip()
    if provider_type == "none":
        logger.info("Using NoneAIProvider (Zero-AI mode active)")
        return NoneAIProvider()
    elif provider_type == "gemini" and settings.GEMINI_API_KEY:
        logger.info("Using GeminiAIProvider (Google Gemini API)")
        return GeminiAIProvider()
    elif provider_type == "openai" and settings.OPENAI_API_KEY:
        logger.info("Using RealAIProvider (OpenAI)")
        return RealAIProvider()
    elif provider_type == "mock":
        logger.info("Using MockAIProvider (Rule-based / Offline)")
        return MockAIProvider()
    else:
        logger.info("Defaulting to NoneAIProvider (No valid AI provider configured)")
        return NoneAIProvider()


class VisualAIEngine:
    """Core Visual AI pipeline coordinating pre-processing, OCR, and AI provider inference."""

    def __init__(self):
        self.provider = get_ai_provider()

    def process_screenshot(self, image_bytes: bytes, context: Dict[str, Any]) -> Dict[str, Any]:
        if not image_bytes:
            return self.provider.classify_activity(
                context.get("domain", ""),
                context.get("title", ""),
                ""
            )

        # 1. OCR text extraction
        ocr_text = ocr_engine.extract_text(image_bytes)
        context["ocr_text"] = ocr_text

        # 2. Visual AI inference
        ai_result = self.provider.analyze_image(image_bytes, context)
        ai_result["ocr_text"] = ocr_text
        return ai_result


visual_ai_engine = VisualAIEngine()

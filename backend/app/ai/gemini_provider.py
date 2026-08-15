import base64
import json
import logging
import requests
from typing import Dict, Any, List
from backend.app.ai.base import AIProvider
from backend.app.ai.none_provider import NoneAIProvider
from backend.app.models.models import ActivityCategory
from backend.app.config import settings

logger = logging.getLogger(__name__)


class GeminiAIProvider(AIProvider):
    """
    Real Gemini AI Provider using Google Gemini REST API.
    Does not crash the application if API calls fail or rate-limits occur.
    """

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.model = settings.GEMINI_MODEL or "gemini-1.5-flash"
        self.fallback = NoneAIProvider()

    def classify_activity(self, domain: str, title: str = "", ocr_text: str = "") -> Dict[str, Any]:
        if not self.api_key:
            return self.fallback.classify_activity(domain, title, ocr_text)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
        prompt = f"""
        Classify this browser activity into EXACTLY ONE category from this list:
        [Programming, Education, Research, Communication, Entertainment, Social Media, Shopping, Productivity, News, Video Meeting, General, Unknown]

        Domain: {domain}
        Title: {title}
        OCR Snippet: {ocr_text[:300]}

        Respond ONLY in JSON format:
        {{
            "category": "CategoryName",
            "activity_type": "Short Activity Type",
            "topic": "Main Subject",
            "summary": "1 sentence contextual summary",
            "confidence": 0.95
        }}
        """

        headers = {"Content-Type": "application/json"}
        body = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }

        try:
            resp = requests.post(url, headers=headers, json=body, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text)

                cat_str = parsed.get("category", "General")
                try:
                    cat_enum = ActivityCategory(cat_str)
                except ValueError:
                    cat_enum = ActivityCategory.GENERAL

                return {
                    "category": cat_enum,
                    "activity_type": parsed.get("activity_type", "Browsing"),
                    "topic": parsed.get("topic", title or domain),
                    "summary": parsed.get("summary", f"User visited {domain}"),
                    "confidence": float(parsed.get("confidence", 0.90)),
                    "model": f"gemini-{self.model}"
                }
            else:
                logger.warning(f"Gemini API returned status {resp.status_code}: {resp.text[:150]}")
                res = self.fallback.classify_activity(domain, title, ocr_text)
                res["model"] = f"gemini-error-{resp.status_code}"
                return res
        except Exception as e:
            logger.error(f"Gemini API exception: {e}")
            return self.fallback.classify_activity(domain, title, ocr_text)

    def analyze_image(self, image_bytes: bytes, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.api_key or not image_bytes:
            return self.fallback.analyze_image(image_bytes, context)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
        domain = context.get("domain", "") if context else ""
        title = context.get("title", "") if context else ""

        prompt = f"""
        Analyze this browser screenshot taken on domain '{domain}' with title '{title}'.
        Classify into EXACTLY ONE category:
        [Programming, Education, Research, Communication, Entertainment, Social Media, Shopping, Productivity, News, Video Meeting, General, Unknown]

        Respond ONLY in JSON format:
        {{
            "category": "CategoryName",
            "activity_type": "Specific Task",
            "topic": "Core Subject",
            "summary": "1 sentence visual summary of user action",
            "confidence": 0.95
        }}
        """

        headers = {"Content-Type": "application/json"}
        body = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": base64_image
                        }
                    }
                ]
            }],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json"
            }
        }

        try:
            resp = requests.post(url, headers=headers, json=body, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text)

                cat_str = parsed.get("category", "General")
                try:
                    cat_enum = ActivityCategory(cat_str)
                except ValueError:
                    cat_enum = ActivityCategory.GENERAL

                return {
                    "category": cat_enum,
                    "activity_type": parsed.get("activity_type", "Visual Activity"),
                    "topic": parsed.get("topic", domain),
                    "summary": parsed.get("summary", f"Visual context on {domain}"),
                    "confidence": float(parsed.get("confidence", 0.90)),
                    "model": f"gemini-{self.model}"
                }
            else:
                return self.fallback.analyze_image(image_bytes, context)
        except Exception as e:
            logger.error(f"Gemini Vision API exception: {e}")
            return self.fallback.analyze_image(image_bytes, context)

    def summarize_session(self, activities: List[Dict[str, Any]]) -> str:
        if not self.api_key or not activities:
            return self.fallback.summarize_session(activities)

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

        activities_summary = [
            f"- {a.get('domain')}: {a.get('title')} ({a.get('duration_seconds', 0)}s, {a.get('category')})"
            for a in activities[:15]
        ]
        prompt = "Summarize this user browser session in 2 concise sentences:\n" + "\n".join(activities_summary)

        headers = {"Content-Type": "application/json"}
        body = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {"maxOutputTokens": 150}
        }

        try:
            resp = requests.post(url, headers=headers, json=body, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return text.strip()
            else:
                return self.fallback.summarize_session(activities)
        except Exception:
            return self.fallback.summarize_session(activities)

import base64
import json
from typing import Dict, Any, List
from backend.app.ai.base import AIProvider
from backend.app.ai.mock_provider import MockAIProvider
from backend.app.models.models import ActivityCategory
from backend.app.config import settings


class RealAIProvider(AIProvider):
    """Real AI Provider communicating with OpenAI API / Multimodal Models."""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model = settings.OPENAI_MODEL
        self.fallback_mock = MockAIProvider()

    def classify_activity(self, domain: str, title: str = "", ocr_text: str = "") -> Dict[str, Any]:
        if not self.api_key:
            return self.fallback_mock.classify_activity(domain, title, ocr_text)

        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)
            prompt = f"""
            Analyze the following browser activity details and classify into ONE category:
            [Programming, Education, Research, Communication, Entertainment, Social Media, Shopping, Productivity, News, Video Meeting, General, Unknown]

            Domain: {domain}
            Title: {title}
            OCR Text snippet: {ocr_text[:500]}

            Return JSON format:
            {{
                "category": "CategoryName",
                "activity_type": "Brief Activity Type",
                "topic": "Main Topic",
                "summary": "1 sentence contextual summary",
                "confidence": 0.90
            }}
            """

            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                max_tokens=250
            )

            data = json.loads(response.choices[0].message.content)
            
            # Map category string to Enum
            cat_str = data.get("category", "General")
            try:
                category_enum = ActivityCategory(cat_str)
            except ValueError:
                category_enum = ActivityCategory.GENERAL

            return {
                "category": category_enum,
                "activity_type": data.get("activity_type", "Browsing"),
                "topic": data.get("topic", title or domain),
                "summary": data.get("summary", f"User visited {domain}"),
                "confidence": float(data.get("confidence", 0.85)),
                "model": self.model
            }
        except Exception as e:
            # Fallback cleanly on error without crashing app
            result = self.fallback_mock.classify_activity(domain, title, ocr_text)
            result["summary"] += f" (OpenAI fallback: {str(e)[:50]})"
            return result

    def analyze_image(self, image_bytes: bytes, context: Dict[str, Any] = None) -> Dict[str, Any]:
        if not self.api_key:
            return self.fallback_mock.analyze_image(image_bytes, context)

        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)

            base64_image = base64.b64encode(image_bytes).decode('utf-8')
            domain = context.get("domain", "") if context else ""
            title = context.get("title", "") if context else ""

            prompt = f"""
            Examine this web browser screenshot taken on domain '{domain}' with title '{title}'.
            Classify into ONE category:
            [Programming, Education, Research, Communication, Entertainment, Social Media, Shopping, Productivity, News, Video Meeting, General, Unknown]

            Return JSON:
            {{
                "category": "CategoryName",
                "activity_type": "Specific sub-activity",
                "topic": "Core subject",
                "summary": "1 sentence visual summary of user's task",
                "confidence": 0.95
            }}
            """

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                            }
                        ]
                    }
                ],
                response_format={"type": "json_object"},
                max_tokens=300
            )

            data = json.loads(response.choices[0].message.content)
            cat_str = data.get("category", "General")
            try:
                category_enum = ActivityCategory(cat_str)
            except ValueError:
                category_enum = ActivityCategory.GENERAL

            return {
                "category": category_enum,
                "activity_type": data.get("activity_type", "Visual Activity"),
                "topic": data.get("topic", domain),
                "summary": data.get("summary", f"Visual context on {domain}"),
                "confidence": float(data.get("confidence", 0.90)),
                "model": self.model
            }
        except Exception:
            return self.fallback_mock.analyze_image(image_bytes, context)

    def summarize_session(self, activities: List[Dict[str, Any]]) -> str:
        if not self.api_key:
            return self.fallback_mock.summarize_session(activities)

        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)

            activities_summary = [
                f"- {a.get('domain')}: {a.get('title')} ({a.get('duration_seconds', 0)}s, {a.get('category')})"
                for a in activities[:15]
            ]
            prompt = f"Summarize this user browser session in 2 concise sentences:\n" + "\n".join(activities_summary)

            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self.fallback_mock.summarize_session(activities)

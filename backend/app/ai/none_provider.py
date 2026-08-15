from typing import Dict, Any, List
from backend.app.ai.base import AIProvider
from backend.app.models.models import ActivityCategory


class NoneAIProvider(AIProvider):
    """
    Zero-AI Provider used when AI_PROVIDER=none.
    Uses pure deterministic domain rules and performs NO AI processing.
    """

    def __init__(self):
        self.domain_map = {
            "github.com": (ActivityCategory.PROGRAMMING, "Software Development"),
            "gitlab.com": (ActivityCategory.PROGRAMMING, "Software Development"),
            "stackoverflow.com": (ActivityCategory.PROGRAMMING, "Software Development"),
            "docs.python.org": (ActivityCategory.PROGRAMMING, "Documentation"),
            "coursera.org": (ActivityCategory.EDUCATION, "Learning"),
            "udemy.com": (ActivityCategory.EDUCATION, "Learning"),
            "khanacademy.org": (ActivityCategory.EDUCATION, "Learning"),
            "scholar.google.com": (ActivityCategory.RESEARCH, "Academic Research"),
            "arxiv.org": (ActivityCategory.RESEARCH, "Academic Research"),
            "gmail.com": (ActivityCategory.COMMUNICATION, "Email"),
            "slack.com": (ActivityCategory.COMMUNICATION, "Messaging"),
            "discord.com": (ActivityCategory.COMMUNICATION, "Messaging"),
            "youtube.com": (ActivityCategory.ENTERTAINMENT, "Video Watching"),
            "netflix.com": (ActivityCategory.ENTERTAINMENT, "Video Streaming"),
            "twitter.com": (ActivityCategory.SOCIAL_MEDIA, "Social Browsing"),
            "x.com": (ActivityCategory.SOCIAL_MEDIA, "Social Browsing"),
            "reddit.com": (ActivityCategory.SOCIAL_MEDIA, "Social Browsing"),
            "amazon.com": (ActivityCategory.SHOPPING, "Online Shopping"),
            "notion.so": (ActivityCategory.PRODUCTIVITY, "Notes / Planning"),
            "trello.com": (ActivityCategory.PRODUCTIVITY, "Project Management"),
            "news.ycombinator.com": (ActivityCategory.NEWS, "Tech News")
        }

    def classify_activity(self, domain: str, title: str = "", ocr_text: str = "") -> Dict[str, Any]:
        clean_domain = domain.lower().replace("www.", "").strip() if domain else ""
        
        category, act_type = self.domain_map.get(clean_domain, (ActivityCategory.GENERAL, "Browsing"))

        return {
            "category": category,
            "activity_type": act_type,
            "topic": title or domain,
            "summary": f"Visited {domain}",
            "confidence": 1.0,
            "model": "none"
        }

    def analyze_image(self, image_bytes: bytes, context: Dict[str, Any] = None) -> Dict[str, Any]:
        domain = context.get("domain", "unknown") if context else "unknown"
        title = context.get("title", "") if context else ""
        res = self.classify_activity(domain, title, "")
        res["summary"] = "Visual AI disabled (AI_PROVIDER=none)"
        return res

    def summarize_session(self, activities: List[Dict[str, Any]]) -> str:
        return "AI summary disabled (AI_PROVIDER=none)."

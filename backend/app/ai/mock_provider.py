from typing import Dict, Any, List
from backend.app.ai.base import AIProvider
from backend.app.models.models import ActivityCategory


class MockAIProvider(AIProvider):
    """
    Mock AI Provider used for offline, keyless operation.
    Explicitly uses deterministic rule-based keyword & domain heuristics.
    """

    def __init__(self):
        self.category_keywords = {
            ActivityCategory.PROGRAMMING: [
                "github", "gitlab", "stackoverflow", "vscode", "pycharm", "python",
                "javascript", "typescript", "fastapi", "react", "docs.python", "terminal",
                "codepen", "leetcode", "bug", "commit", "pr", "repo"
            ],
            ActivityCategory.EDUCATION: [
                "coursera", "udemy", "khanacademy", "edx", "tutorial", "course",
                "lecture", "learn", "study", "wikipedia", "mit.edu", "stanford.edu"
            ],
            ActivityCategory.RESEARCH: [
                "scholar.google", "arxiv", "sciencedirect", "researchgate", "paper",
                "journal", "doc", "documentation", "guide", "benchmark"
            ],
            ActivityCategory.COMMUNICATION: [
                "gmail", "slack", "discord", "teams", "outlook", "telegram",
                "whatsapp", "mail", "inbox", "message"
            ],
            ActivityCategory.ENTERTAINMENT: [
                "youtube", "netflix", "twitch", "spotify", "hulu", "hbo",
                "gaming", "steam", "ign", "movie", "anime"
            ],
            ActivityCategory.SOCIAL_MEDIA: [
                "twitter", "x.com", "reddit", "linkedin", "facebook", "instagram",
                "tiktok", "pinterest"
            ],
            ActivityCategory.SHOPPING: [
                "amazon", "ebay", "walmart", "target", "shopify", "cart",
                "checkout", "store", "buy", "deal"
            ],
            ActivityCategory.PRODUCTIVITY: [
                "notion", "trello", "jira", "asana", "google docs", "google sheets",
                "calendar", "linear", "todoist"
            ],
            ActivityCategory.NEWS: [
                "cnn", "bbc", "nytimes", "reuters", "techcrunch", "hn",
                "news.ycombinator", "theverge", "news"
            ],
            ActivityCategory.VIDEO_MEETING: [
                "zoom", "meet.google", "teams.microsoft", "webex"
            ]
        }

    def classify_activity(self, domain: str, title: str = "", ocr_text: str = "") -> Dict[str, Any]:
        combined_text = f"{domain} {title} {ocr_text}".lower()

        matched_category = ActivityCategory.GENERAL
        highest_score = 0

        for category, keywords in self.category_keywords.items():
            score = sum(1 for kw in keywords if kw in combined_text)
            if score > highest_score:
                highest_score = score
                matched_category = category

        confidence = min(0.5 + (highest_score * 0.15), 0.95) if highest_score > 0 else 0.40

        # Refine activity type
        activity_type = "Browsing"
        if matched_category == ActivityCategory.PROGRAMMING:
            activity_type = "Software Development"
        elif matched_category == ActivityCategory.EDUCATION:
            activity_type = "Learning / Coursework"
        elif matched_category == ActivityCategory.ENTERTAINMENT:
            activity_type = "Media Consumption"
        elif matched_category == ActivityCategory.COMMUNICATION:
            activity_type = "Messaging / Email"

        return {
            "category": matched_category,
            "activity_type": activity_type,
            "topic": title if title else domain,
            "summary": f"[MOCK AI] User is browsing {domain} ({title or 'No Title'})",
            "confidence": round(confidence, 2),
            "model": "mock-v1"
        }

    def analyze_image(self, image_bytes: bytes, context: Dict[str, Any] = None) -> Dict[str, Any]:
        domain = context.get("domain", "unknown") if context else "unknown"
        title = context.get("title", "") if context else ""
        ocr_text = context.get("ocr_text", "") if context else ""
        
        classification = self.classify_activity(domain, title, ocr_text)
        classification["summary"] = f"[MOCK VISUAL AI] In-memory analysis of screen on {domain}."
        return classification

    def summarize_session(self, activities: List[Dict[str, Any]]) -> str:
        if not activities:
            return "No activities recorded in this session."

        domains = list(set([a.get("domain", "") for a in activities if a.get("domain")]))
        categories = [a.get("category", "General") for a in activities]
        top_cat = max(set(categories), key=categories.count) if categories else "General"

        return (
            f"[MOCK AI Summary] User spent a session engaged in {top_cat} across "
            f"{len(activities)} tab events (Domains: {', '.join(domains[:4])})."
        )

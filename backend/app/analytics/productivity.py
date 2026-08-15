from typing import List, Dict, Any
from backend.app.models.models import ActivityEvent, ActivityCategory


class ProductivityEngine:
    """Computes transparent, application-defined productivity score on a 0-100 scale."""

    CATEGORY_WEIGHTS = {
        ActivityCategory.PROGRAMMING: 1.0,
        ActivityCategory.EDUCATION: 1.0,
        ActivityCategory.RESEARCH: 0.85,
        ActivityCategory.PRODUCTIVITY: 0.80,
        ActivityCategory.COMMUNICATION: 0.50,
        ActivityCategory.NEWS: 0.40,
        ActivityCategory.GENERAL: 0.50,
        ActivityCategory.VIDEO_MEETING: 0.70,
        ActivityCategory.SHOPPING: -0.40,
        ActivityCategory.SOCIAL_MEDIA: -0.60,
        ActivityCategory.ENTERTAINMENT: -0.80,
        ActivityCategory.UNKNOWN: 0.0
    }

    def compute_score(self, activities: List[ActivityEvent]) -> Dict[str, Any]:
        if not activities:
            return {
                "score": 0,
                "breakdown": {},
                "disclaimer": "No activity recorded yet."
            }

        total_duration = sum(a.duration_seconds for a in activities)
        if total_duration <= 0:
            return {"score": 0, "breakdown": {}, "disclaimer": "No activity recorded yet."}

        weighted_points = 0.0
        breakdown = {}

        for act in activities:
            weight = self.CATEGORY_WEIGHTS.get(act.category, 0.0)
            contrib = (act.duration_seconds / total_duration) * weight * 50
            weighted_points += contrib
            cat_name = act.category.value if hasattr(act.category, 'value') else str(act.category)
            breakdown[cat_name] = breakdown.get(cat_name, 0.0) + contrib

        final_score = int(round(max(0, min(100, 50 + weighted_points))))

        return {
            "score": final_score,
            "breakdown": {k: round(v, 1) for k, v in breakdown.items()},
            "disclaimer": "Application-defined productivity score estimate based on browser category classification."
        }


productivity_engine = ProductivityEngine()

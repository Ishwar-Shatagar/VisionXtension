from datetime import datetime, date
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.models.models import ActivityEvent, BrowserSession, ActivityCategory
from backend.app.schemas.schemas import InsightResponse
from backend.app.ai.vision import get_ai_provider


class InsightService:

    def generate_daily_insights(self, db: Session, target_date: date = None) -> InsightResponse:
        if target_date is None:
            target_date = date.today()

        date_str = target_date.strftime("%Y-%m-%d")
        
        # Fetch activities for target date
        activities = db.query(ActivityEvent).all()
        day_activities = [
            a for a in activities 
            if a.timestamp and a.timestamp.date() == target_date
        ]

        if not day_activities:
            return InsightResponse(
                date=date_str,
                summary="No activity recorded yet.",
                top_categories=[],
                longest_session_duration="0s",
                productive_periods="N/A",
                main_activity="None",
                distraction_periods="N/A",
                recommendations=["No activity recorded yet. Enable VisionXtention monitoring to track browser activity."]
            )

        # 1. Top categories
        cat_counts: Dict[str, int] = {}
        for a in day_activities:
            cat_val = a.category.value if hasattr(a.category, 'value') else str(a.category)
            cat_counts[cat_val] = cat_counts.get(cat_val, 0) + a.duration_seconds

        sorted_cats = sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)
        top_categories = [c[0] for c in sorted_cats[:3]]

        # 2. Longest session
        sessions = db.query(BrowserSession).all()
        day_sessions = [s for s in sessions if s.start_time and s.start_time.date() == target_date]
        longest_sec = max([s.duration_seconds for s in day_sessions], default=0)
        longest_str = f"{longest_sec // 60}m" if longest_sec >= 60 else f"{longest_sec}s"

        # 3. Dynamic session / period stats from timestamps
        first_act = day_activities[0].timestamp.strftime("%H:%M") if day_activities and day_activities[0].timestamp else "N/A"
        last_act = day_activities[-1].timestamp.strftime("%H:%M") if day_activities and day_activities[-1].timestamp else "N/A"
        active_range = f"{first_act} - {last_act}" if first_act != "N/A" else "N/A"

        main_act = top_categories[0] if top_categories else "None"

        ai_provider = get_ai_provider()
        ai_summary = ai_provider.summarize_session([
            {"domain": a.domain, "title": a.title, "duration_seconds": a.duration_seconds, "category": a.category.value}
            for a in day_activities
        ])

        return InsightResponse(
            date=date_str,
            summary=ai_summary,
            top_categories=top_categories,
            longest_session_duration=longest_str,
            productive_periods=active_range,
            main_activity=main_act,
            distraction_periods="N/A",
            recommendations=[
                f"Your primary activity today was focused on {main_act}."
            ]
        )


insight_service = InsightService()

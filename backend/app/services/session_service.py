from datetime import datetime, timedelta
from typing import List
from sqlalchemy.orm import Session
from backend.app.models.models import ActivityEvent, BrowserSession, ActivityCategory
from backend.app.ai.vision import get_ai_provider


class SessionService:

    def detect_and_cluster_sessions(self, db: Session) -> List[BrowserSession]:
        """Cluster unassigned activities into logical sessions based on 15-minute gap threshold."""
        unassigned_events = db.query(ActivityEvent).filter(
            ActivityEvent.session_id == None
        ).order_by(ActivityEvent.timestamp.asc()).all()

        if not unassigned_events:
            return db.query(BrowserSession).order_by(BrowserSession.start_time.desc()).all()

        sessions_created = []
        current_group: List[ActivityEvent] = []
        MAX_GAP = timedelta(minutes=15)

        for event in unassigned_events:
            if not current_group:
                current_group.append(event)
            else:
                last_event = current_group[-1]
                time_gap = event.timestamp - (last_event.timestamp + timedelta(seconds=last_event.duration_seconds))
                if time_gap <= MAX_GAP:
                    current_group.append(event)
                else:
                    new_session = self._create_session_from_group(db, current_group)
                    sessions_created.append(new_session)
                    current_group = [event]

        if current_group:
            new_session = self._create_session_from_group(db, current_group)
            sessions_created.append(new_session)

        return db.query(BrowserSession).order_by(BrowserSession.start_time.desc()).all()

    def _create_session_from_group(self, db: Session, group: List[ActivityEvent]) -> BrowserSession:
        start_time = group[0].timestamp
        last_event = group[-1]
        end_time = last_event.timestamp + timedelta(seconds=last_event.duration_seconds)
        total_duration = sum(e.duration_seconds for e in group)

        # Primary category determination
        categories = [e.category for e in group]
        primary_cat = max(set(categories), key=categories.count) if categories else ActivityCategory.GENERAL

        # AI Session summary
        ai_provider = get_ai_provider()
        activities_dict = [
            {"domain": e.domain, "title": e.title, "duration_seconds": e.duration_seconds, "category": e.category.value}
            for e in group
        ]
        summary = ai_provider.summarize_session(activities_dict)

        session = BrowserSession(
            start_time=start_time,
            end_time=end_time,
            duration_seconds=total_duration,
            primary_category=primary_cat,
            session_type=f"{primary_cat.value} Session",
            summary=summary
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        # Assign session_id to events
        for event in group:
            event.session_id = session.id
        db.commit()

        return session


session_service = SessionService()

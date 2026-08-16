import base64
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import ActivityEvent, AIAnalysis, ActivityCategory
from backend.app.schemas.schemas import ActivityCreate, ActivityAnalyzeRequest
from backend.app.privacy.filter import privacy_filter_instance
from backend.app.ai.vision import visual_ai_engine, get_ai_provider


class ActivityService:

    def create_activity(self, db: Session, payload: ActivityCreate) -> ActivityEvent:
        # 1. Privacy filter check
        privacy_flagged = privacy_filter_instance.is_domain_excluded(payload.domain)
        clean_url = privacy_filter_instance.sanitize_url(payload.url or "")

        # 2. Perform AI classification
        ai_provider = get_ai_provider()
        ai_res = ai_provider.classify_activity(payload.domain, payload.title or "", "")

        # 3. Create ActivityEvent ORM record
        activity = ActivityEvent(
            timestamp=payload.timestamp or datetime.now(timezone.utc).replace(tzinfo=None),
            domain=payload.domain,
            url=clean_url if not privacy_flagged else "https://[PRIVACY_FILTERED]",
            title=payload.title if not privacy_flagged else "[PRIVACY FILTERED SITE]",
            category=ai_res["category"],
            activity_type=ai_res["activity_type"],
            duration_seconds=max(payload.duration_seconds, 1),
            ai_summary=ai_res["summary"],
            ai_confidence=ai_res["confidence"],
            privacy_flagged=privacy_flagged
        )

        db.add(activity)
        db.commit()
        db.refresh(activity)

        # 4. Store or update linked AIAnalysis (upsert to avoid UNIQUE constraint failures)
        existing_analysis = db.query(AIAnalysis).filter(AIAnalysis.activity_id == activity.id).first()
        if existing_analysis:
            existing_analysis.category = ai_res["category"]
            existing_analysis.activity_type = ai_res["activity_type"]
            existing_analysis.topic = ai_res["topic"]
            existing_analysis.summary = ai_res["summary"]
            existing_analysis.confidence = ai_res["confidence"]
            existing_analysis.model = ai_res.get("model", existing_analysis.model)
            db.commit()
        else:
            analysis = AIAnalysis(
                activity_id=activity.id,
                category=ai_res["category"],
                activity_type=ai_res["activity_type"],
                topic=ai_res["topic"],
                summary=ai_res["summary"],
                confidence=ai_res["confidence"],
                model=ai_res.get("model", "unknown")
            )
            db.add(analysis)
            db.commit()

        # 5. Handle optional in-memory screenshot analysis if supplied and not privacy flagged
        if payload.screenshot_base64 and not privacy_flagged:
            try:
                image_bytes = base64.b64decode(payload.screenshot_base64)
                visual_res = visual_ai_engine.process_screenshot(
                    image_bytes,
                    {"domain": payload.domain, "title": payload.title or ""}
                )
                activity.category = visual_res["category"]
                activity.activity_type = visual_res.get("activity_type", activity.activity_type)
                activity.ai_summary = visual_res["summary"]
                activity.ai_confidence = visual_res["confidence"]
                activity.ocr_text = visual_res.get("ocr_text", "")
                db.commit()
                db.refresh(activity)
            except Exception:
                pass

        return activity

    def get_activities(
        self,
        db: Session,
        limit: int = 100,
        offset: int = 0,
        category: Optional[str] = None
    ) -> List[ActivityEvent]:
        query = db.query(ActivityEvent).order_by(ActivityEvent.timestamp.desc())
        if category:
            query = query.filter(ActivityEvent.category == category)
        return query.offset(offset).limit(limit).all()

    def delete_activities(self, db: Session) -> int:
        count = db.query(ActivityEvent).delete()
        db.commit()
        return count


activity_service = ActivityService()

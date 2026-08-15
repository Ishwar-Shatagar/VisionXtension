import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.models.models import PrivacySettings
from backend.app.schemas.schemas import PrivacySettingsResponse, PrivacySettingsUpdate
from backend.app.config import settings

router = APIRouter(prefix="/privacy", tags=["Privacy"])


@router.get("", response_model=PrivacySettingsResponse)
def get_privacy_settings(db: Session = Depends(get_db)):
    """Retrieve user privacy preferences and domain exclusions."""
    ps = db.query(PrivacySettings).first()
    if not ps:
        ps = PrivacySettings(
            monitoring_enabled=settings.DEFAULT_MONITORING,
            visual_ai_enabled=False,
            screenshot_analysis_enabled=False,
            privacy_mode=settings.DEFAULT_PRIVACY_MODE,
            sensitive_blocking=True,
            store_screenshots=False,
            data_retention_days=30,
            excluded_domains=json.dumps(settings.EXCLUDED_DOMAINS_DEFAULT)
        )
        db.add(ps)
        db.commit()
        db.refresh(ps)

    excluded_list = json.loads(ps.excluded_domains) if ps.excluded_domains else []
    return PrivacySettingsResponse(
        id=ps.id,
        monitoring_enabled=ps.monitoring_enabled,
        visual_ai_enabled=ps.visual_ai_enabled,
        screenshot_analysis_enabled=ps.screenshot_analysis_enabled,
        privacy_mode=ps.privacy_mode,
        sensitive_blocking=ps.sensitive_blocking,
        store_screenshots=ps.store_screenshots,
        data_retention_days=ps.data_retention_days,
        excluded_domains=excluded_list,
        updated_at=ps.updated_at
    )


@router.put("", response_model=PrivacySettingsResponse)
def update_privacy_settings(payload: PrivacySettingsUpdate, db: Session = Depends(get_db)):
    """Update user privacy preferences and domain exclusion list."""
    ps = db.query(PrivacySettings).first()
    if not ps:
        ps = PrivacySettings()
        db.add(ps)

    ps.monitoring_enabled = payload.monitoring_enabled
    ps.visual_ai_enabled = payload.visual_ai_enabled
    ps.screenshot_analysis_enabled = payload.screenshot_analysis_enabled
    ps.privacy_mode = payload.privacy_mode
    ps.sensitive_blocking = payload.sensitive_blocking
    ps.store_screenshots = payload.store_screenshots
    ps.data_retention_days = payload.data_retention_days
    ps.excluded_domains = json.dumps(payload.excluded_domains)

    db.commit()
    db.refresh(ps)

    return PrivacySettingsResponse(
        id=ps.id,
        monitoring_enabled=ps.monitoring_enabled,
        visual_ai_enabled=ps.visual_ai_enabled,
        screenshot_analysis_enabled=ps.screenshot_analysis_enabled,
        privacy_mode=ps.privacy_mode,
        sensitive_blocking=ps.sensitive_blocking,
        store_screenshots=ps.store_screenshots,
        data_retention_days=ps.data_retention_days,
        excluded_domains=payload.excluded_domains,
        updated_at=ps.updated_at
    )

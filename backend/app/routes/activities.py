import base64
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.schemas.schemas import (
    ActivityCreate, ActivityResponse, ActivityAnalyzeRequest, AIAnalysisResponse
)
from backend.app.services.activity_service import activity_service
from backend.app.ai.vision import visual_ai_engine

import logging

logger = logging.getLogger("visionxtention")

router = APIRouter(prefix="/activities", tags=["Activities"])


@router.post("", response_model=ActivityResponse, status_code=status.HTTP_201_CREATED)
def create_activity(payload: ActivityCreate, db: Session = Depends(get_db)):
    """Record new browser activity event sent from Chrome extension."""
    logger.info(f"[VisionXtention] Activity received: {payload.domain} ({payload.duration_seconds}s)")
    activity = activity_service.create_activity(db, payload)
    logger.info(f"[VisionXtention] Activity saved to SQLite (ID: {activity.id})")
    return activity


@router.get("", response_model=List[ActivityResponse])
def get_activities(
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Retrieve recorded browser activities with optional category filtering."""
    return activity_service.get_activities(db, limit=limit, offset=offset, category=category)


@router.delete("", status_code=status.HTTP_200_OK)
def delete_activities(db: Session = Depends(get_db)):
    """Delete all activity records (Privacy feature)."""
    count = activity_service.delete_activities(db)
    return {"message": "Activities deleted successfully", "count": count}


@router.post("/analyze", response_model=AIAnalysisResponse)
def analyze_activity_screen(payload: ActivityAnalyzeRequest, db: Session = Depends(get_db)):
    """Perform Visual AI & OCR analysis on screenshot byte buffer."""
    image_bytes = None
    if payload.screenshot_base64:
        try:
            image_bytes = base64.b64decode(payload.screenshot_base64)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid Base64 screenshot format.")

    ai_res = visual_ai_engine.process_screenshot(
        image_bytes,
        {"domain": payload.domain, "title": payload.title or "", "url": payload.url or ""}
    )

    return AIAnalysisResponse(
        category=ai_res["category"],
        activity_type=ai_res.get("activity_type", "Browsing"),
        topic=ai_res.get("topic", payload.domain),
        summary=ai_res["summary"],
        confidence=ai_res["confidence"],
        model=ai_res.get("model", "mock-v1")
    )

from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.schemas.schemas import (
    BrowserStateCreate, BrowserStateResponse, TabIntelligenceItem, LiveFeedItem
)
from backend.app.services.intelligence_service import intelligence_service

router = APIRouter(tags=["Real-Time Browser Intelligence"])


@router.post("/browser/state", response_model=BrowserStateResponse, status_code=status.HTTP_200_OK)
def update_browser_state(payload: BrowserStateCreate, db: Session = Depends(get_db)):
    """Post real-time browser open tabs, active tab, and window snapshot from extension."""
    state = intelligence_service.update_browser_state(db, payload)
    return intelligence_service.get_browser_state(db)


@router.get("/browser/state", response_model=BrowserStateResponse)
def get_browser_state(db: Session = Depends(get_db)):
    """Retrieve current real-time browser snapshot for dashboard overview panel."""
    return intelligence_service.get_browser_state(db)


@router.get("/intelligence/tabs", response_model=List[TabIntelligenceItem])
def get_tab_history_intelligence(db: Session = Depends(get_db)):
    """Retrieve detailed per-domain tab usage analytics, session stats, and revisit metrics."""
    return intelligence_service.get_tab_history_intelligence(db)


@router.get("/activities/live-feed", response_model=List[LiveFeedItem])
def get_live_activity_feed(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    """Retrieve real-time timestamped browser activity event feed."""
    return intelligence_service.get_live_activity_feed(db, limit=limit)

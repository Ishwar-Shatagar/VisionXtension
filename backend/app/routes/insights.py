from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.schemas.schemas import InsightResponse
from backend.app.services.insight_service import insight_service

router = APIRouter(prefix="/insights", tags=["Insights"])


@router.get("", response_model=InsightResponse)
def get_insights(target_date: str = None, db: Session = Depends(get_db)):
    """Retrieve daily AI-generated insights and recommendations."""
    return insight_service.generate_daily_insights(db)

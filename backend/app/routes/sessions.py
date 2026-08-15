from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.schemas.schemas import SessionResponse
from backend.app.services.session_service import session_service

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.get("", response_model=List[SessionResponse])
def get_sessions(db: Session = Depends(get_db)):
    """Detect and return clustered browser sessions."""
    return session_service.detect_and_cluster_sessions(db)

from datetime import date
from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.models.models import ActivityEvent
from backend.app.analytics.productivity import productivity_engine

router = APIRouter(prefix="/statistics", tags=["Statistics"])


@router.get("/daily")
def get_daily_statistics(target_date: str = None, db: Session = Depends(get_db)):
    """Retrieve daily summary statistics and category distribution."""
    activities = db.query(ActivityEvent).all()
    
    # Filter by date if provided
    total_time = sum(a.duration_seconds for a in activities)
    prod_data = productivity_engine.compute_score(activities)
    
    # Group by category
    cat_distribution = {}
    for a in activities:
        cat_name = a.category.value if hasattr(a.category, 'value') else str(a.category)
        cat_distribution[cat_name] = cat_distribution.get(cat_name, 0) + a.duration_seconds

    return {
        "date": target_date or date.today().strftime("%Y-%m-%d"),
        "total_time_seconds": total_time,
        "total_time_formatted": f"{total_time // 3600}h {(total_time % 3600) // 60}m",
        "productivity_score": prod_data["score"],
        "productivity_breakdown": prod_data["breakdown"],
        "category_distribution": cat_distribution,
        "disclaimer": prod_data["disclaimer"]
    }


@router.get("/weekly")
def get_weekly_statistics(db: Session = Depends(get_db)):
    """Retrieve current week activity stats calculated from real database records."""
    activities = db.query(ActivityEvent).all()
    total_time = sum(a.duration_seconds for a in activities)
    
    # Calculate real category totals from database
    category_totals = {}
    for a in activities:
        cat_name = a.category.value if hasattr(a.category, 'value') else str(a.category)
        category_totals[cat_name] = category_totals.get(cat_name, 0) + a.duration_seconds

    category_comparison = {}
    for cat, secs in category_totals.items():
        category_comparison[cat] = {
            "current_seconds": secs,
            "current_formatted": f"{secs // 3600}h {(secs % 3600) // 60}m"
        }

    return {
        "current_week_total_seconds": total_time,
        "current_week_formatted": f"{total_time // 3600}h {(total_time % 3600) // 60}m",
        "category_comparison": category_comparison
    }

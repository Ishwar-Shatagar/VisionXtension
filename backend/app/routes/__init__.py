from backend.app.routes.activities import router as activities_router
from backend.app.routes.sessions import router as sessions_router
from backend.app.routes.statistics import router as statistics_router
from backend.app.routes.insights import router as insights_router
from backend.app.routes.privacy import router as privacy_router
from backend.app.routes.browser import router as browser_router

__all__ = [
    "activities_router", "sessions_router", "statistics_router",
    "insights_router", "privacy_router", "browser_router"
]

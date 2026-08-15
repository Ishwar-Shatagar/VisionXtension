import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.config import settings
from backend.app.db import init_db
from backend.app.routes import (
    activities_router, sessions_router, statistics_router,
    insights_router, privacy_router, browser_router
)

# Setup application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("visionxtention")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup & shutdown events."""
    logger.info("Initializing VisionXtention Database Schema...")
    init_db()
    logger.info(f"VisionXtention Backend active on {settings.HOST}:{settings.PORT} (AI_PROVIDER={settings.AI_PROVIDER})")
    yield
    logger.info("VisionXtention Backend shutting down...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="VisionXtention: AI-Powered Visual Browser Activity Understanding, Monitoring and Analytics System API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS Configuration for Chrome Extension & Dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(activities_router, prefix=settings.API_V1_PREFIX)
app.include_router(sessions_router, prefix=settings.API_V1_PREFIX)
app.include_router(statistics_router, prefix=settings.API_V1_PREFIX)
app.include_router(insights_router, prefix=settings.API_V1_PREFIX)
app.include_router(privacy_router, prefix=settings.API_V1_PREFIX)
app.include_router(browser_router, prefix=settings.API_V1_PREFIX)


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for Chrome Extension and Dashboard."""
    provider_str = settings.AI_PROVIDER.lower().strip()
    
    # Determine AI provider connection status
    ai_status = "none"
    if provider_str == "none":
        ai_status = "none"
    elif provider_str == "mock":
        ai_status = "mock"
    elif provider_str == "openai":
        ai_status = "connected" if settings.OPENAI_API_KEY else "not_configured"
    elif provider_str == "gemini":
        ai_status = "connected" if settings.GEMINI_API_KEY else "not_configured"
    else:
        ai_status = "not_configured"

    return {
        "status": "ok",
        "backend": "connected",
        "ai_provider": provider_str,
        "ai_status": ai_status
    }

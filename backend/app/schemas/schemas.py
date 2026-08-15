from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict
from backend.app.models.models import ActivityCategory


# --- Activity Schemas ---
class ActivityBase(BaseModel):
    domain: str
    url: Optional[str] = None
    title: Optional[str] = None
    duration_seconds: int = 0
    activity_type: Optional[str] = "Browsing"


class ActivityCreate(ActivityBase):
    timestamp: Optional[datetime] = None
    screenshot_base64: Optional[str] = None  # Optional in-memory screenshot payload


class ActivityResponse(ActivityBase):
    id: int
    timestamp: datetime
    category: ActivityCategory
    session_id: Optional[int] = None
    ai_summary: Optional[str] = None
    ai_confidence: float = 0.0
    privacy_flagged: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ActivityAnalyzeRequest(BaseModel):
    activity_id: Optional[int] = None
    domain: str
    title: Optional[str] = None
    url: Optional[str] = None
    screenshot_base64: Optional[str] = None


# --- AI Analysis Schemas ---
class AIAnalysisResponse(BaseModel):
    category: ActivityCategory
    activity_type: str
    topic: str
    summary: str
    confidence: float
    model: str = "mock-v1"

    model_config = ConfigDict(from_attributes=True)


# --- Session Schemas ---
class SessionResponse(BaseModel):
    id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: int
    primary_category: ActivityCategory
    session_type: str
    summary: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Privacy Settings Schemas ---
class PrivacySettingsBase(BaseModel):
    monitoring_enabled: bool = False
    visual_ai_enabled: bool = False
    screenshot_analysis_enabled: bool = False
    privacy_mode: bool = True
    sensitive_blocking: bool = True
    store_screenshots: bool = False
    data_retention_days: int = 30
    excluded_domains: List[str] = []


class PrivacySettingsUpdate(PrivacySettingsBase):
    pass


class PrivacySettingsResponse(PrivacySettingsBase):
    id: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Statistics & Insights Schemas ---
class DailyStatisticsResponse(BaseModel):
    date: str
    total_time_seconds: int
    productive_time_seconds: int
    session_count: int
    top_domain: Optional[str] = None
    productivity_score: int
    ai_summary: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class InsightResponse(BaseModel):
    date: str
    summary: str
    top_categories: List[str]
    longest_session_duration: str
    productive_periods: str
    main_activity: str
    distraction_periods: str
    recommendations: List[str]


# --- Live Browser Overview & Tab Intelligence Schemas ---
class BrowserStateCreate(BaseModel):
    total_open_tabs: int = 1
    background_tabs_count: int = 0
    window_count: int = 1
    active_tab_domain: Optional[str] = None
    active_tab_title: Optional[str] = None
    active_tab_url: Optional[str] = None
    currently_open_domains: List[str] = []
    open_tabs_detail: List[Dict[str, Any]] = []


class BrowserStateResponse(BaseModel):
    total_open_tabs: int
    background_tabs_count: int
    window_count: int
    active_tab_domain: Optional[str]
    active_tab_title: Optional[str]
    active_tab_url: Optional[str]
    time_spent_current_tab_seconds: int
    time_spent_formatted: str
    last_activity_timestamp: datetime
    currently_open_domains: List[str]
    open_tabs_detail: List[Dict[str, Any]] = []

    model_config = ConfigDict(from_attributes=True)


class TabIntelligenceItem(BaseModel):
    domain: str
    times_opened: int
    total_duration_seconds: int
    total_duration_formatted: str
    session_count: int
    avg_session_duration_seconds: int
    avg_session_duration_formatted: str
    first_opened: str
    last_opened: str
    last_active_ago: str
    is_currently_open: bool
    category: str


class LiveFeedItem(BaseModel):
    id: int
    timestamp_str: str
    domain: str
    title: Optional[str] = None
    category: str
    activity_type: str
    duration_formatted: str
    ai_summary: Optional[str] = None

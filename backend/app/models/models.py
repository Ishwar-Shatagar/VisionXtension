import enum
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, Enum, ForeignKey
)
from sqlalchemy.orm import relationship
from backend.app.db import Base


class ActivityCategory(str, enum.Enum):
    PROGRAMMING = "Programming"
    EDUCATION = "Education"
    RESEARCH = "Research"
    COMMUNICATION = "Communication"
    ENTERTAINMENT = "Entertainment"
    SOCIAL_MEDIA = "Social Media"
    SHOPPING = "Shopping"
    PRODUCTIVITY = "Productivity"
    NEWS = "News"
    VIDEO_MEETING = "Video Meeting"
    GENERAL = "General"
    UNKNOWN = "Unknown"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, default="default_user")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    activities = relationship("ActivityEvent", back_populates="user")
    sessions = relationship("BrowserSession", back_populates="user")
    privacy_settings = relationship("PrivacySettings", back_populates="user", uselist=False)


class ActivityEvent(Base):
    __tablename__ = "activity_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), index=True)
    domain = Column(String, index=True)
    url = Column(Text, nullable=True)
    title = Column(String, nullable=True)
    category = Column(Enum(ActivityCategory), default=ActivityCategory.UNKNOWN, index=True)
    activity_type = Column(String, default="Browsing")
    session_id = Column(Integer, ForeignKey("browser_sessions.id"), nullable=True)
    duration_seconds = Column(Integer, default=0)
    ai_summary = Column(Text, nullable=True)
    ai_confidence = Column(Float, default=0.0)
    ocr_text = Column(Text, nullable=True)
    privacy_flagged = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    user = relationship("User", back_populates="activities")
    session = relationship("BrowserSession", back_populates="activities")
    ai_analysis = relationship("AIAnalysis", back_populates="activity", uselist=False, cascade="all, delete-orphan")


class BrowserSession(Base):
    __tablename__ = "browser_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    start_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), index=True)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    primary_category = Column(Enum(ActivityCategory), default=ActivityCategory.UNKNOWN)
    session_type = Column(String, default="General Session")
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    user = relationship("User", back_populates="sessions")
    activities = relationship("ActivityEvent", back_populates="session")


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activity_events.id", ondelete="CASCADE"), unique=True)
    category = Column(Enum(ActivityCategory), default=ActivityCategory.UNKNOWN)
    activity_type = Column(String, nullable=True)
    topic = Column(String, nullable=True)
    summary = Column(Text, nullable=True)
    confidence = Column(Float, default=0.0)
    model = Column(String, default="mock-v1")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    activity = relationship("ActivityEvent", back_populates="ai_analysis")


class PrivacySettings(Base):
    __tablename__ = "privacy_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True)
    monitoring_enabled = Column(Boolean, default=False)
    visual_ai_enabled = Column(Boolean, default=False)
    screenshot_analysis_enabled = Column(Boolean, default=False)
    privacy_mode = Column(Boolean, default=True)
    sensitive_blocking = Column(Boolean, default=True)
    store_screenshots = Column(Boolean, default=False)
    data_retention_days = Column(Integer, default=30)
    excluded_domains = Column(Text, default="[]")  # JSON string array
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

    user = relationship("User", back_populates="privacy_settings")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String, index=True)  # e.g. "Focus Mode Interruption", "Anomaly", "Long Session"
    severity = Column(String, default="INFO")  # INFO, WARNING, CRITICAL
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))


class DailyStatistics(Base):
    __tablename__ = "daily_statistics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, index=True, unique=True)  # YYYY-MM-DD
    total_time_seconds = Column(Integer, default=0)
    productive_time_seconds = Column(Integer, default=0)
    session_count = Column(Integer, default=0)
    top_domain = Column(String, nullable=True)
    productivity_score = Column(Integer, default=50)
    ai_summary = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))


class LiveBrowserState(Base):
    __tablename__ = "live_browser_state"

    id = Column(Integer, primary_key=True, index=True)
    total_open_tabs = Column(Integer, default=1)
    background_tabs_count = Column(Integer, default=0)
    window_count = Column(Integer, default=1)
    active_tab_domain = Column(String, nullable=True)
    active_tab_title = Column(String, nullable=True)
    active_tab_url = Column(Text, nullable=True)
    active_tab_start_time = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    last_activity_timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None))
    currently_open_domains = Column(Text, default="[]")  # JSON string array of domains
    open_tabs_detail_json = Column(Text, default="[]")   # JSON string array of detailed open tabs dicts
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None))

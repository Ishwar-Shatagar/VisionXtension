import os
from typing import List, Union
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "VisionXtension"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = ["*"]
    
    # Database
    DATABASE_URL: str = "sqlite:///./visionxtention.db"
    
    # AI Provider Configuration
    # Options: none | mock | gemini | openai
    AI_PROVIDER: str = "none"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"
    
    # Screenshot & Visual AI policy
    VISUAL_AI_INTERVAL_SECONDS: int = 30
    ENABLE_SCREENSHOT_STORAGE: bool = False
    MAX_SCREENSHOT_RETENTION_DAYS: int = 7
    
    # Privacy Defaults
    DEFAULT_PRIVACY_MODE: bool = True
    DEFAULT_MONITORING: bool = False
    EXCLUDED_DOMAINS_DEFAULT: List[str] = [
        "bank.com", "paypal.com", "accounts.google.com", 
        "login.live.com", "chase.com", "wellsfargo.com",
        "chase.com", "citibank.com", "capitalone.com", "stripe.com"
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

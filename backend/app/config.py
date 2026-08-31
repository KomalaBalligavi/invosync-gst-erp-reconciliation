"""Application settings and environment configuration."""

import os
from decimal import Decimal
from typing import List, Union
from dotenv import find_dotenv, load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Automatically locate and load .env file from root or backend directory
load_dotenv(find_dotenv(usecwd=True))
load_dotenv(".env")
load_dotenv("../.env")


class Settings(BaseSettings):
    """InvoSync application configuration."""
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    # Project Info
    APP_NAME: str = "InvoSync — AI-Powered GST-ERP Invoice Reconciliation"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API & CORS
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost:5173", "http://localhost:3000", "*"]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                import json
                try:
                    return json.loads(v)
                except Exception:
                    pass
            return [x.strip() for x in v.split(",") if x.strip()]
        return v
    
    # AI Service Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash"
    
    # Default Reconciliation Thresholds (User-configurable in UI)
    DEFAULT_AMOUNT_TOLERANCE: Decimal = Decimal("1.00")
    DEFAULT_DATE_TOLERANCE_DAYS: int = 3
    DEFAULT_FUZZY_THRESHOLD: float = 90.0
    DEFAULT_AI_CONFIDENCE_THRESHOLD: float = 0.75

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.GEMINI_API_KEY:
            self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")


settings = Settings()

"""
Configuration settings for the BI Chart API
"""
import os
from typing import Optional


class Settings:
    """Application settings"""
    
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "mysql://root:123456@localhost:3306/bi_charts")
    
    # Redis settings
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    REDIS_CACHE_EXPIRE: int = int(os.getenv("REDIS_CACHE_EXPIRE", "3600"))  # 1 hour default
    
    # API settings
    API_TIMEOUT: int = int(os.getenv("API_TIMEOUT", "30"))  # 30 seconds default
    
    # CORS settings
    ALLOWED_ORIGINS: list = ["*"]
    
    # Debug mode
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"


# Global settings instance
settings = Settings()

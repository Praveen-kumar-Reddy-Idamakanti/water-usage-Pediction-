"""
Core Configuration Settings
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Basic app configuration
    PROJECT_NAME: str = "Water Usage Prediction API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Server configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # AI Model paths
    AI_MODEL_PATH: str = "../../AI/model/week1_2_results/model_comparison/best_models"
    AI_DATA_PATH: str = "../../AI/Water-Usage-Dataset/processed/datasets"
    AI_MODEL_BASE_PATH: str = "../../AI/model"
    
    # Database (for future use)
    DATABASE_URL: Optional[str] = None
    
    # Redis (for future use)
    REDIS_URL: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Performance settings
    MAX_BATCH_SIZE: int = 1000
    PREDICTION_TIMEOUT_SECONDS: int = 30
    CACHE_TTL_SECONDS: int = 3600
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Application
    app_name: str = "Meta Ad Campaign Automation"
    app_version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Meta API
    meta_app_id: str
    meta_app_secret: str
    meta_access_token: str
    meta_ad_account_id: str
    meta_page_id: str
    meta_api_version: str = "v19.0"
    
    # Database
    database_url: str
    db_echo: bool = False
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_password: Optional[str] = None
    
    # Email Notifications
    email_enabled: bool = False
    email_host: str = "smtp.gmail.com"
    email_port: int = 587
    email_username: str = ""
    email_password: str = ""
    email_from: str = ""
    email_to: str = ""
    
    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Webhook
    webhook_verify_token: str
    webhook_secret: str
    
    # Monitoring & Automation
    performance_sync_interval: int = 300  # seconds
    auto_pause_threshold_cpa: float = 100.0
    auto_pause_threshold_ctr: float = 0.5
    enable_auto_optimization: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

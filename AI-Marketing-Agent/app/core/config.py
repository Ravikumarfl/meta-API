from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings for AI Marketing Agent."""
    
    # Application
    app_name: str = "Fortyva AI Marketing Agent"
    app_version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8002
    
    # OpenAI
    openai_api_key: str = "your_openai_api_key_here"
    openai_model: str = "gpt-4-turbo-preview"
    
    # Agent Settings
    agent_max_iterations: int = 10
    agent_temperature: float = 0.7
    enable_autonomous_mode: bool = True
    
    # Facebook Marketing API
    facebook_app_id: str = ""
    facebook_app_secret: str = ""
    facebook_access_token: str = ""
    facebook_ad_account_id: str = ""
    facebook_business_id: str = ""
    facebook_page_id: str = ""
    
    # Campaign Defaults
    default_campaign_budget: int = 5000  # $50.00 in cents
    default_campaign_duration: int = 7  # days
    
    # Optional fields
    database_url: Optional[str] = None
    from_email: Optional[str] = None
    secret_key: str = "change-this-in-production"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/agent.log"
    
    # CORS
    cors_origins: str = "*"
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

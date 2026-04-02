"""Configuration management for frontend application."""
from pydantic_settings import BaseSettings


class FrontendSettings(BaseSettings):
    """Frontend configuration from environment variables."""
    
    backend_url: str = "http://localhost:8000"
    camera_index: int = 0
    confirmation_threshold: float = 1.5
    min_confidence: float = 0.7
    
    class Config:
        env_file = ".env"
        env_prefix = "FRONTEND_"


settings = FrontendSettings()

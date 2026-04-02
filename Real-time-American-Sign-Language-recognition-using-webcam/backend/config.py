"""Configuration management for backend service."""
import logging
from typing import List
from pydantic_settings import BaseSettings


class BackendSettings(BaseSettings):
    """Backend configuration from environment variables."""
    
    model_path: str = "model/asl_model.h5"
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = ["*"]
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_prefix = "BACKEND_"


def setup_logging(log_level: str = "INFO"):
    """Configure logging for the application."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


settings = BackendSettings()
setup_logging(settings.log_level)

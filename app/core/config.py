"""
Configuration settings
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Database settings
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "supermarket_user"
    db_password: str = "supermarket_pass"
    db_name: str = "supermarket_db"
    
    # Security
    secret_key: str = "supermarket-secret-key-2024"
    debug: bool = False
    
    # Application
    app_name: str = "Supermarket Management System"
    app_version: str = "1.0.0"
    
    # Database connection pool
    db_pool_size: int = 10
    db_max_overflow: int = 20
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
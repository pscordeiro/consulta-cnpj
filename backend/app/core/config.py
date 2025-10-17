"""
Application configuration and settings
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings"""

    # API Settings
    API_TITLE: str = "CNPJ Receita Federal API"
    API_VERSION: str = "1.0.0"
    API_DESCRIPTION: str = "API para consulta de dados de empresas na base da Receita Federal"

    # Database Settings
    RECEITA_DB_HOST: str = os.getenv('RECEITA_DB_HOST', 'localhost')
    RECEITA_DB_PORT: int = int(os.getenv('RECEITA_DB_PORT', 5432))
    RECEITA_DB_NAME: str = os.getenv('RECEITA_DB_NAME', 'receita_cnpj')
    RECEITA_DB_USER: str = os.getenv('RECEITA_DB_USER', 'postgres')
    RECEITA_DB_PASSWORD: str = os.getenv('RECEITA_DB_PASSWORD', '')

    # Connection Pool Settings
    DB_POOL_MIN_SIZE: int = 5
    DB_POOL_MAX_SIZE: int = 20

    # CORS Settings
    CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # Upload Settings
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {'.xlsx', '.xls'}

    class Config:
        case_sensitive = True


settings = Settings()

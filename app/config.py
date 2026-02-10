"""
Application configuration settings.
"""
from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Personal Financial AI Assistant"
    debug: bool = False
    secret_key: str = "change-me-in-production"
    
    # Database
    database_url: str = "sqlite:///./financial_assistant.db"
    
    # LLM Configuration
    llm_provider: str = "openai"  # "openai" or "ollama"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-3.5-turbo"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"
    
    # Categories for expense classification
    expense_categories: list[str] = [
        "Food & Dining",
        "Transport",
        "Shopping",
        "Bills & Utilities",
        "Entertainment",
        "Healthcare",
        "Education",
        "Travel",
        "Groceries",
        "Personal Care",
        "Investments",
        "Income",
        "Transfer",
        "Other"
    ]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

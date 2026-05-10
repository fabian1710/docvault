from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "docvault"

    # ChromaDB
    chromadb_host: str = "localhost"
    chromadb_port: int = 8001

    # Inference backends
    ocr_backend: str = "local"
    llm_backend: str = "local"
    embedding_backend: str = "local"

    # Model names — local
    ocr_model_local: str = ""
    llm_model_local: str = ""
    embedding_model_local: str = ""

    # Model names — cloud
    ocr_model_cloud: str = ""
    llm_model_cloud: str = ""
    embedding_model_cloud: str = ""

    # LiteLLM
    litellm_api_key: Optional[str] = None
    litellm_api_base: Optional[str] = None

    # Ollama
    ollama_base_url: str = "http://localhost:11434"

    # Pipeline
    pipeline_mode: str = "two_stage"

    # Telegram
    telegram_bot_token: Optional[str] = None
    telegram_allowed_user_ids: str = ""

    # Storage
    storage_path: str = "./storage"

    # CORS — space-separated list of allowed origins
    # Default covers the two ports Vite uses in dev (5173 primary, 5174 fallback)
    cors_origins: str = "http://localhost:5173 http://localhost:5174 http://localhost:3000"

    # App version
    version: str = "0.1.0"

    @property
    def allowed_telegram_user_ids(self) -> list[int]:
        if not self.telegram_allowed_user_ids:
            return []
        return [int(uid.strip()) for uid in self.telegram_allowed_user_ids.split(",") if uid.strip()]


settings = Settings()

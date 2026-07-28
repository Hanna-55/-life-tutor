from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite+aiosqlite:///lifetutor.db"
    database_sync_url: str = "sqlite:///lifetutor.db"

    # LLM Chat (DeepSeek — free credits for new users)
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    chat_model: str = "deepseek-chat"

    # Embedding (local sentence-transformers — no API needed)
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 384

    # App
    user_id: str = "default"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

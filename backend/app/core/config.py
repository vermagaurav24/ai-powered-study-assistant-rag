from functools import lru_cache

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


class Settings(BaseSettings):
    app_name: str
    environment: str

    host: str
    port: int

    database_url: str
    sync_database_url: str
    redis_url: str
    qdrant_url: str

    jwt_secret_key: str
    jwt_algorithm: str
    jwt_access_token_expire_minutes: int

    redis_cache_ttl: int = 300

    ollama_model: str = "qwen2.5:3b"
    ollama_vision_model: str = "qwen2.5vl:3b"

    embedding_model_name: str = (
        "BAAI/bge-small-en-v1.5"
    )

    ollama_base_url: str = (
        "http://host.docker.internal:11434"
    )

    # ollama_model: str = "qwen2.5:3b"
    ollama_vision_model: str = "qwen2.5vl:3b"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


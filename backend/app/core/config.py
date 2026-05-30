from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "TimetableForge API"
    database_url: str = "postgresql+asyncpg://horarios:horarios@localhost:5432/horarios"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"
    cors_origins: list[str] = ["http://localhost:3000"]
    jwt_secret_key: str = "super-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 24

    class Config:
        env_file = ".env"


settings = Settings()

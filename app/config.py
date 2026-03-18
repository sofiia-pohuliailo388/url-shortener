from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/url_shortener"
    BASE_URL: str = "http://localhost:8000"
    DEBUG: bool = False
    SHORT_CODE_LENGTH: int = 7

    class Config:
        env_file = ".env"


settings = Settings()

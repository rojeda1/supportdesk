from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None, case_sensitive=False)

    DATABASE_URL: str
    JWT_SECRET: str = "change-me"
    JWT_EXPIRES_MINUTES: int = 60

    COOKIE_NAME: str = "sd_session"
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: str = "lax"  # lax|strict|none
    
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASS: str = ""
    SMTP_FROM: str = "SupportDesk <no-reply@example.com>"
    SMTP_TLS: str = "1"

    REDIS_URL: str = "redis://redis:6379/0"

settings = Settings()

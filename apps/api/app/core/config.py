from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "VR Monitor API"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql+asyncpg://vrmonitor:vrmonitor@10.36.170.111:5432/vrmonitor"
    REDIS_URL: str = "redis://10.36.170.111:6379/0"

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Shared secret used by the collector service to call /internal/metrics/ingest
    INTERNAL_SERVICE_TOKEN: str

    # SMTP for alert notifications and weekly reports. If SMTP_HOST is empty,
    # emails are logged instead of sent (useful for local dev without a mail server).
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "vr-monitor@empresa.com"
    SMTP_USE_TLS: bool = True

    REPORTS_DIR: str = "storage/reports"

    # Comma-separated, e.g. "http://10.36.170.111:3000,http://192.168.1.10:3000"
    # (kept as a plain string instead of a JSON array — much less fragile to quote
    # correctly across different shells/editors, especially on Windows)
    CORS_ORIGINS: str = "http://10.36.170.111:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()

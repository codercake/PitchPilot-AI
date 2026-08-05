"""
PitchPilot AI — Application Configuration

Uses pydantic-settings for type-safe environment variable management.
All settings are validated at startup; missing required vars cause immediate failure.
"""

from functools import lru_cache
from typing import List

from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class RazorpayPlan(BaseModel):
    """A single pricing tier definition (mirrors a Razorpay plan id)."""

    name: str
    plan_id: str
    amount: float
    currency: str = "INR"
    billing_cycle: str = "monthly"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- General ----
    APP_NAME: str = "PitchPilot AI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # ---- Backend ----
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # ---- Database ----
    POSTGRES_USER: str = "pitchpilot"
    POSTGRES_PASSWORD: str = "pitchpilot_secret_2026"
    POSTGRES_DB: str = "pitchpilot_db"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def DATABASE_URL_SYNC(self) -> str:
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # ---- Redis ----
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    # ---- JWT Auth ----
    JWT_SECRET_KEY: str = "change-this-to-a-secure-random-string-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---- OpenAI ----
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_MAX_TOKENS: int = 4096

    # ---- Razorpay ----
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""
    RAZORPAY_WEBHOOK_SECRET: str = ""

    # ---- Celery ----
    @property
    def CELERY_BROKER_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/1"

    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/2"

    # ---- Frontend / App ----
    FRONTEND_APP_URL: str = "http://localhost:3000"
    # (alias kept for backward-compat since payment_service references it)
    NEXT_PUBLIC_APP_URL: str = "http://localhost:3000"

    # ---- SMTP Email Sending ----
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "PitchPilot AI"
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    EMAIL_SENDING_ENABLED: bool = True
    FOLLOWUP_DAYS_DEFAULT: int = 3

    # ---- Razorpay Plans (Free / Pro / Team) ----
    # Override with real plan ids via env var RAZORPAY_PLANS='{"pro":{"plan_id":"...",...}}'
    RAZORPAY_PLANS: dict[str, RazorpayPlan] = Field(
        default_factory=lambda: {
            "free": RazorpayPlan(name="Free", plan_id="", amount=0.0),
            "pro": RazorpayPlan(name="Pro", plan_id="plan_pro_123", amount=999.0),
            "team": RazorpayPlan(name="Team", plan_id="plan_team_456", amount=2499.0),
        }
    )

    # ---- Rate Limiting ----
    API_RATE_LIMIT_AI: str = "10/minute"

    @field_validator("RAZORPAY_PLANS", mode="before")
    @classmethod
    def assemble_razorpay_plans(cls, v):
        # Accept a JSON string from env; otherwise fall through to the default factory.
        if isinstance(v, str):
            import json

            try:
                raw = json.loads(v)
                return {k: RazorpayPlan(**item) for k, item in raw.items()}
            except (json.JSONDecodeError, TypeError):
                return v
        return v

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — loaded once at startup."""
    return Settings()

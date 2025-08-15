from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
import os

class Settings(BaseSettings):
    # Backend settings
    PROJECT_NAME: str = "AI Insights"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"

    # Timezone
    TIMEZONE: str = "Europe/Berlin"

    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/ai_insights_db"

    # Auth (Clerk)
    CLERK_SECRET_KEY: str = "your_clerk_secret_key"
    CLERK_PUBLISHABLE_KEY: str = "your_clerk_publishable_key"
    CLERK_JWT_ISSUER: str = "https://your-issuer.clerk.accounts.dev"

    # AI (OpenAI)
    OPENAI_API_KEY: str = "your_openai_api_key"
    WHISPER_API_MODEL: str = "whisper-1"
    LLM_MODEL: str = "gpt-4o"

    # Payments (Stripe)
    STRIPE_API_KEY: str = "your_stripe_api_key"
    STRIPE_WEBHOOK_SECRET: str = "your_stripe_webhook_secret"
    STRIPE_PRO_PRICE_ID: str = "price_123abc"

    # Usage Limits (defaults for Free plan)
    DEFAULT_FREE_LIMIT_MINUTES: int = 30
    DEFAULT_FREE_LIMIT_DOCS: int = 5

    # Frontend URL for CORS
    # In a real setup, this would be a list of allowed origins
    FRONTEND_URL: AnyHttpUrl = "http://localhost:3000"

    # Observability
    POSTHOG_API_KEY: str | None = None # Or Plausible

    # File uploads
    UPLOAD_DIR: str = "/app/ai-insights/apps/backend/uploads"

    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = 'utf-8'

settings = Settings()

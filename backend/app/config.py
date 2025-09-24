from typing import List, Optional
import logging
import os
from pathlib import Path
from pydantic import AnyHttpUrl, field_validator, model_validator
from pydantic_settings import BaseSettings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Settings(BaseSettings):
    PROJECT_NAME: str = "MinistryMate"
    API_V1_STR: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql://ministrymate:ministrymate123@localhost:5432/ministrymate"
    DATABASE_TEST_URL: str = "postgresql://ministrymate:ministrymate123@localhost:5432/ministrymate_test"

    # JWT
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    CELERY_BROKER_URL: str = "redis://localhost:6379"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379"

    # Application
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    TESTING: bool = False
    ALLOWED_HOSTS: str = "localhost,127.0.0.1"
    CORS_ORIGINS: str = ""

    
    @field_validator("DATABASE_URL", mode="after")
    @classmethod
    def validate_database_url(cls, v):
        if not v:
            raise ValueError(
                "DATABASE_URL is required. Please set it in your .env file or "
                "as an environment variable. Example: "
                "postgresql://user:password@localhost:5432/ministrymate"
            )
        return v

    @field_validator("DATABASE_TEST_URL", mode="after")
    @classmethod
    def validate_database_test_url(cls, v):
        if not v:
            raise ValueError(
                "DATABASE_TEST_URL is required. Please set it in your .env file or "
                "as an environment variable. Example: "
                "postgresql://user:password@localhost:5432/ministrymate_test"
            )
        return v

    # Properties to convert string fields to lists
    @property
    def allowed_hosts_list(self) -> List[str]:
        """Get ALLOWED_HOSTS as a list"""
        if isinstance(self.ALLOWED_HOSTS, str):
            return [host.strip() for host in self.ALLOWED_HOSTS.split(",")]
        return self.ALLOWED_HOSTS

    @property
    def cors_origins_list(self) -> List[AnyHttpUrl]:
        """Get CORS_ORIGINS as a list of URLs"""
        if isinstance(self.CORS_ORIGINS, str):
            origins = []
            for origin in self.CORS_ORIGINS.split(","):
                origin = origin.strip()
                if origin:
                    origins.append(AnyHttpUrl(origin))
            return origins
        return self.CORS_ORIGINS

    @property
    def payment_currencies_list(self) -> List[str]:
        """Get PAYMENT_CURRENCIES as a list"""
        if isinstance(self.PAYMENT_CURRENCIES, str):
            return [currency.strip().upper() for currency in self.PAYMENT_CURRENCIES.split(",")]
        return self.PAYMENT_CURRENCIES

    @property
    def payment_gateways_list(self) -> List[str]:
        """Get PAYMENT_GATEWAYS as a list"""
        if isinstance(self.PAYMENT_GATEWAYS, str):
            return [gateway.strip().lower() for gateway in self.PAYMENT_GATEWAYS.split(",")]
        return self.PAYMENT_GATEWAYS

    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "noreply@ministrymate.com"

    # Payment Processing - Stripe
    STRIPE_PUBLISHABLE_KEY: str = ""
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""
    STRIPE_API_VERSION: str = "2023-10-16"

    # Payment Processing - PayPal
    PAYPAL_CLIENT_ID: str = ""
    PAYPAL_CLIENT_SECRET: str = ""
    PAYPAL_WEBHOOK_ID: str = ""
    PAYPAL_ENVIRONMENT: str = "sandbox"  # sandbox or live

    # Payment Processing - General
    PAYMENT_CURRENCIES: str = "USD,CAD,EUR,GBP"
    DEFAULT_CURRENCY: str = "USD"
    PAYMENT_GATEWAYS: str = "stripe,paypal"

    # Tax Receipt Configuration
    TAX_RECEIPT_ENABLE: bool = True
    TAX_RECEIPT_ORGANIZATION_NAME: str = "MinistryMate Church"
    TAX_RECEIPT_ORGANIZATION_ADDRESS: str = ""
    TAX_RECEIPT_ORGANIZATION_PHONE: str = ""
    TAX_RECEIPT_ORGANIZATION_EMAIL: str = ""
    TAX_RECEIPT_SIGNATURE_NAME: str = "Church Administrator"
    TAX_RECEIPT_SIGNATURE_TITLE: str = "Administrator"

    # Financial Reporting
    FINANCIAL_REPORT_ENABLE: bool = True
    FINANCIAL_REPORT_TIMEZONE: str = "UTC"
    FINANCIAL_REPORT_CURRENCY: str = "USD"

    # Recurring Donations
    RECURRING_DONATIONS_ENABLE: bool = True
    RECURRING_DONATION_RETRY_ATTEMPTS: int = 3
    RECURRING_DONATION_RETRY_INTERVAL: int = 3  # days

    # Webhook Configuration
    WEBHOOK_TIMEOUT: int = 30
    WEBHOOK_MAX_RETRIES: int = 3

    # File Storage
    UPLOAD_DIR: str = "uploads"
    RECEIPT_DIR: str = "uploads/receipts"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB

    # PostgreSQL Configuration
    ENABLE_PG_TENANT_GUC: bool = False  # Enable PostgreSQL custom GUC parameters for tenant isolation

    # PostgreSQL environment variables (for setup_database.py)
    PGHOST: str = "localhost"
    PGPORT: str = "5432"
    PGSUPERUSER: str = "ministrymate"
    PGSUPERPASS: str = "ministrymate123"

    class Config:
        env_file = str(Path(__file__).parent.parent / ".env")
        env_file_encoding = "utf-8"

    @model_validator(mode="after")
    def validate_environment_config(self):
        """Validate configuration after all fields are set."""
        # Log a warning if using default credentials in production
        if "ministrymate123" in self.DATABASE_URL and self.ENVIRONMENT != "development":
            logger.warning(
                "Using default database credentials in production environment. "
                "This is not secure. Please update your DATABASE_URL with secure credentials."
            )
        return self

settings = Settings()
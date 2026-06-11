import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET", "dev-jwt-secret")

    # Database
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = os.getenv("DB_PORT", "3306")
    DB_NAME = os.getenv("DB_NAME", "indian_grocery_db")
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "rootroot")
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Anthropic
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    AGENT_MODE = os.getenv("AGENT_MODE", "copilot")
    AGENT_CRON_DAY = os.getenv("AGENT_CRON_DAY", "monday")
    AGENT_CRON_HOUR = int(os.getenv("AGENT_CRON_HOUR", "6"))

    # Email
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

    # Store
    STORE_NAME = os.getenv("STORE_NAME", "Spice & Rice Indian Grocery")
    STORE_EMAIL = os.getenv("STORE_EMAIL", "")
    STORE_PHONE = os.getenv("STORE_PHONE", "")
    STORE_ADDRESS = os.getenv("STORE_ADDRESS", "")
    STORE_WEBSITE = os.getenv("STORE_WEBSITE", "")
    FREE_DELIVERY_THRESHOLD = float(os.getenv("FREE_DELIVERY_THRESHOLD", "75"))

    # Redis / Celery
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL

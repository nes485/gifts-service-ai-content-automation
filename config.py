"""
Application configuration, loaded from environment variables (.env).
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central place for all environment-driven settings."""

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    WORDPRESS_BASE_URL = os.getenv("WORDPRESS_BASE_URL")
    WORDPRESS_USERNAME = os.getenv("WORDPRESS_USERNAME")
    WORDPRESS_APPLICATION_PASSWORD = os.getenv("WORDPRESS_APPLICATION_PASSWORD")

    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = os.getenv("SMTP_PORT", "587")
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    NOTIFICATION_RECIPIENT_EMAIL = os.getenv("NOTIFICATION_RECIPIENT_EMAIL")

    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

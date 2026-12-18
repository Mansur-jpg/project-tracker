"""Настройки приложения."""
import os


class Config:
    PROJECT_ENV = os.getenv("PROJECT_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "development-key-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///project_tracker.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = PROJECT_ENV == "production"
    REMEMBER_COOKIE_SECURE = PROJECT_ENV == "production"

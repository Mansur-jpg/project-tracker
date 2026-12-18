"""Настройки приложения."""
import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-key-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///project_tracker.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

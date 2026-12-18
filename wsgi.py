"""Точка входа для WSGI-хостинга."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().with_name(".env"))
os.environ["PROJECT_ENV"] = "production"

from app import create_app

application = create_app()

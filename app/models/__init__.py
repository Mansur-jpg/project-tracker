"""Импорт моделей регистрирует таблицы в SQLAlchemy."""
from app.models.user import User
from app.models.project import Project
from app.models.task import Task
from app.models.github_stat import GitHubStat
from app.models.schedule import ScheduleSlot
from app.models.task_completion import TaskCompletion

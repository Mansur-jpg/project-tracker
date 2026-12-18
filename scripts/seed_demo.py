"""Создаёт отдельный локальный аккаунт для демонстрации."""
import os
from datetime import date, timedelta
from pathlib import Path
from app import create_app
from app.extensions import db
from app.models import User, Project, Task


def main():
    if os.getenv("RENDER"):
        raise SystemExit("Демо-данные разрешены только локально.")
    password = os.getenv("DEMO_PASSWORD")
    if not password or len(password) < 8:
        raise SystemExit("Задайте DEMO_PASSWORD длиной от 8 символов.")
    app = create_app()
    with app.app_context():
        database = db.engine.url
        expected = Path(app.instance_path) / "project_tracker.db"
        if database.get_backend_name() != "sqlite" or not database.database or Path(database.database).resolve() != expected.resolve():
            raise SystemExit("Используйте стандартную локальную SQLite-базу.")
        if User.query.filter_by(email="demo@example.com").first():
            raise SystemExit("Демо-аккаунт уже существует. Данные оставлены без изменений.")
        user = User(username="Демо", email="demo@example.com")
        user.set_password(password)
        today = date.today()
        examples = [
            ("Учебный сайт", [
                ("Создать макет", 3, 3, "Medium", "Done", -3),
                ("Подключить формы", 4, 1, "High", "In Progress", 2),
                ("Проверить страницы", 2, 0, "Medium", "Todo", 5)]),
            ("Анализ данных", [
                ("Очистить CSV", 2, 2.5, "High", "Done", -2),
                ("Построить графики", 5, 1, "High", "In Progress", -1),
                ("Написать выводы", 2, 0, "Medium", "Todo", 9)]),
        ]
        for name, tasks in examples:
            project = Project(name=name, owner=user, description="Учебный пример для защиты.")
            for title, plan, fact, priority, status, offset in tasks:
                project.tasks.append(Task(title=title, estimated_hours=plan, actual_hours=fact,
                                          priority=priority, status=status,
                                          deadline=today + timedelta(days=offset)))
        db.session.add(user)
        db.session.commit()
        print("Локальный демо-аккаунт создан. Email: demo@example.com")


if __name__ == "__main__":
    main()

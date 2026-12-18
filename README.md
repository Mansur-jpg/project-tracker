# Project Tracker

Лёгкий браузерный менеджер проектов с аналитикой рисков и умным планированием.

Это начальный каркас: большинство модулей пока являются заглушками. Существующий аналитический код и CSV нужно перенести отдельно, сохранив уже выполненную работу.

## Стек
Python 3.10+, Flask, Jinja2, WTForms, SQLite, SQLAlchemy, pandas, NumPy, Matplotlib, Bootstrap 5, GitHub REST API, requests.

## Запуск
1. Создать виртуальное окружение.
2. `pip install -r requirements.txt`
3. Скопировать `.env.example` в `.env` и задать `SECRET_KEY`.
4. `python run.py`

## Этапы
1. Конфигурация и расширения.
2. Модели SQLite / SQLAlchemy.
3. Авторизация.
4. CRUD проектов и задач.
5. GitHub API.
6. Аналитика.
7. Расписание и SmartPlanner.
8. Интерфейс, тесты и деплой.

Не добавляйте реальные секреты в Git. `.env` исключён через `.gitignore`.

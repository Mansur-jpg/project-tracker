"""Создаёт приватный .env на хостинге, если файла ещё нет."""
import os
import secrets
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent
    database = root / "instance" / "project_tracker.db"
    database.parent.mkdir(parents=True, exist_ok=True)
    env = root / ".env"
    content = (
        "PROJECT_ENV=production\n"
        f"SECRET_KEY={secrets.token_hex(32)}\n"
        f"DATABASE_URL=sqlite:///{database.as_posix()}\n"
        "GITHUB_TOKEN=\n"
    )
    try:
        descriptor = os.open(env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise SystemExit(".env уже существует. Проверьте его вручную; файл не изменён.")
    with os.fdopen(descriptor, "w", encoding="utf-8") as file:
        file.write(content)
    print("Создан приватный .env. Секрет не выводится.")


if __name__ == "__main__":
    main()

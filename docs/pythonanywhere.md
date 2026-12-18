# Публикация на PythonAnywhere

## Подготовка

Нужен бесплатный аккаунт PythonAnywhere и доступ к репозиторию GitHub. Инструкция рассчитана на публичный репозиторий.

1. В PythonAnywhere откройте Consoles → Bash.
2. Склонируйте проект и установите зависимости. Замените USERNAME своим именем на PythonAnywhere. Выберите версию Python, доступную в Web и в терминале.

```bash
git clone https://github.com/Mansur-jpg/project-tracker.git
cd project-tracker
mkvirtualenv --python=/usr/bin/python3.13 tracker-env
pip install -r requirements.txt
python -m scripts.configure_pythonanywhere
```

Скрипт создаёт приватный .env с новым случайным ключом и абсолютным путём SQLite. Повторный запуск сохраняет существующий файл без изменений. Если .env уже есть, проверьте настройки в нём. Файл и база не должны попадать в Git.

## Настройка сайта

1. В разделе Web выберите Add a new web app → Manual configuration и ту же версию Python, что у tracker-env.
2. В поле Virtualenv укажите /home/USERNAME/.virtualenvs/tracker-env.
3. Откройте WSGI configuration file и замените содержимое следующим кодом, подставив USERNAME.

```python
import sys

project_path = "/home/USERNAME/project-tracker"
if project_path not in sys.path:
    sys.path.insert(0, project_path)

from wsgi import application
```

4. При желании настройте Static files: URL /static/ и путь /home/USERNAME/project-tracker/app/static.
5. Нажмите Reload и откройте HTTPS-адрес из раздела Web.
6. Зарегистрируйте отдельный аккаунт для защиты, создайте проект и задачи. Проверьте расписание, графики и синхронизацию публичного репозитория GitHub.
7. Перезагрузите приложение через Reload и убедитесь, что данные сохранились.

## Обновление

В Bash откройте папку проекта, активируйте окружение через workon tracker-env, выполните git pull и при изменении зависимостей pip install -r requirements.txt. Затем нажмите Reload в Web.

## Если возникла ошибка

Посмотрите Error log в разделе Web. Для проверки пути базы используйте абсолютный путь в DATABASE_URL. WSGI требует SECRET_KEY длиной от 32 символов и устанавливает защищённые cookies. Используйте HTTPS.

На бесплатном тарифе исходящие запросы ограничены разрешёнными доменами. GitHub находится в списке разрешённых, синхронизацию нужно проверить на сайте.

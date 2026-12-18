"""Фабрика Flask-приложения."""
def create_app(config_object=None):
    from flask import Flask
    app = Flask(__name__)
    app.config.from_object(config_object or "app.config.Config")
    # TODO: подключить расширения и зарегистрировать Blueprint.
    return app

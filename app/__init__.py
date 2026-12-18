"""Фабрика Flask-приложения."""
from flask import Flask
from dotenv import load_dotenv
from app.extensions import db, login_manager, csrf


def create_app(config_object=None):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object or "app.config.Config")
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Войдите, чтобы продолжить."

    from app.models import User
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.projects import projects_bp
    from app.routes.tasks import tasks_bp
    from app.routes.analytics import analytics_bp
    from app.routes.schedule import schedule_bp

    @login_manager.user_loader
    def load_user(user_id):
        if not user_id.isdigit():
            return None
        return db.session.get(User, int(user_id))

    for blueprint in (main_bp, auth_bp, projects_bp, tasks_bp, analytics_bp, schedule_bp):
        app.register_blueprint(blueprint)

    from app.services.insights import STATUS_LABELS, PRIORITY_LABELS, russian_date, project_summary

    @app.context_processor
    def display_helpers():
        return {"status_labels": STATUS_LABELS, "priority_labels": PRIORITY_LABELS,
                "russian_date": russian_date, "project_summary": project_summary}

    with app.app_context():
        db.create_all()
    return app

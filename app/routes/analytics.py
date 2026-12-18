"""Аналитика текущего пользователя."""
from flask import Blueprint, render_template, Response, abort
from flask_login import current_user, login_required
from app.services.analyzer import task_frame, summary, chart_png

analytics_bp = Blueprint("analytics", __name__, url_prefix="/analytics")
CHARTS = {"status": "Статусы", "priority": "Приоритеты", "risk": "Риски",
          "load": "Дедлайны", "hours": "План и факт", "overrun": "Переработка",
          "github": "GitHub"}


@analytics_bp.route("/")
@login_required
def index():
    frame = task_frame(current_user.projects)
    return render_template("analytics/index.html", stats=summary(frame), charts=CHARTS)


@analytics_bp.route("/chart/<kind>.png")
@login_required
def chart(kind):
    if kind not in CHARTS:
        abort(404)
    if kind == "github":
        from app.services.analyzer import github_chart
        image = github_chart(current_user.projects)
    else:
        image = chart_png(task_frame(current_user.projects), kind)
    return Response(image, mimetype="image/png")

"""Аналитика текущего пользователя."""
from flask import Blueprint, render_template, Response, abort
from flask_login import current_user, login_required
from app.services.analyzer import task_frame, chart_png, github_chart
from app.services.insights import activity, task_distribution, project_summary

analytics_bp = Blueprint("analytics", __name__, url_prefix="/analytics")
CHARTS = {"status": "Статусы", "priority": "Приоритеты", "risk": "Риски",
          "load": "Дедлайны", "hours": "План и факт", "overrun": "Переработка",
          "github": "GitHub"}


@analytics_bp.route("/")
@login_required
def index():
    projects = current_user.projects
    tasks = [task for project in projects for task in project.tasks]
    distribution = task_distribution(tasks)
    weekly = activity(tasks)
    maximum = max((day["count"] for day in weekly), default=0) or 1
    summaries = [(project, project_summary(project)) for project in projects]
    completed_projects = sum(stats["total"] > 0 and stats["done"] == stats["total"]
                             for _, stats in summaries)
    empty_projects = sum(stats["total"] == 0 for _, stats in summaries)
    return render_template("analytics/index.html", projects=projects, tasks_count=len(tasks),
                           completed_projects=completed_projects, empty_projects=empty_projects,
                           active_projects=len(projects) - completed_projects - empty_projects,
                           distribution=distribution, weekly=weekly, maximum=maximum,
                           summaries=summaries)


@analytics_bp.route("/chart/<kind>.png")
@login_required
def chart(kind):
    if kind not in CHARTS:
        abort(404)
    image = github_chart(current_user.projects) if kind == "github" else chart_png(
        task_frame(current_user.projects), kind)
    return Response(image, mimetype="image/png")

"""Главная страница."""
from datetime import date
from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user, login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def dashboard():
    today = date.today()
    tasks = [task for project in current_user.projects for task in project.tasks]
    active = [task for task in tasks if task.status != "Done"]
    due = sorted((task for task in active if task.deadline), key=lambda task: task.deadline)
    today_tasks = [task for task in active if task.deadline == today]
    overdue = [task for task in active if task.deadline and task.deadline < today]
    return render_template("main/dashboard.html", today=today, tasks=today_tasks,
                           overdue=overdue, next_task=due[0] if due else None,
                           total=len(tasks), done=len(tasks) - len(active))

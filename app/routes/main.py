"""Главная страница."""
from datetime import datetime
from flask import Blueprint, render_template
from flask_login import current_user, login_required
from app.services.insights import daily_progress, project_summary

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def dashboard():
    now = datetime.now()
    today = now.date()
    tasks = [task for project in current_user.projects for task in project.tasks]
    slots = current_user.slots
    planned_ids = {slot.task_id for slot in slots if slot.date == today and slot.task_id}
    today_tasks = [task for task in tasks if task.status != "Done" and
                   (task.deadline == today or task.id in planned_ids)]
    overdue = [task for task in tasks if task.status != "Done" and task.deadline and task.deadline < today]
    progress = daily_progress(tasks, slots, today)
    greeting = "Доброе утро" if now.hour < 12 else "Добрый день" if now.hour < 18 else "Добрый вечер"
    return render_template("main/dashboard.html", today=today, greeting=greeting,
                           tasks=today_tasks, overdue=overdue, progress=progress,
                           total=len(tasks), done=sum(task.status == "Done" for task in tasks),
                           projects_count=len(current_user.projects))

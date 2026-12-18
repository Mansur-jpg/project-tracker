"""Календарь, доступность и пересчёт расписания."""
from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from app.extensions import db
from app.models import ScheduleSlot
from app.services.planner import build_plan
from app.services.insights import WEEKDAYS

schedule_bp = Blueprint("schedule", __name__, url_prefix="/schedule")


@schedule_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "settings":
            try:
                hours = float(request.form.get("hours", ""))
                if not 0.5 <= hours <= 16:
                    raise ValueError
            except ValueError:
                flash("Укажите от 0.5 до 16 часов.", "warning")
            else:
                current_user.work_hours_per_day = hours
                flash("Дневная норма сохранена. Пересчитайте план.", "success")
        elif action == "restriction":
            try:
                day = date.fromisoformat(request.form.get("date", ""))
                kind = request.form.get("kind")
                if kind not in ("rest", "meeting", "normal"):
                    raise ValueError
                ScheduleSlot.query.filter_by(user_id=current_user.id, date=day, task_id=None).delete()
                if kind != "normal":
                    db.session.add(ScheduleSlot(user_id=current_user.id, date=day, kind=kind))
                flash("Тип дня сохранён. Пересчитайте план.", "success")
            except ValueError:
                flash("Проверьте дату и тип дня.", "warning")
        elif action == "plan":
            ScheduleSlot.query.filter(ScheduleSlot.user_id == current_user.id,
                                      ScheduleSlot.task_id.isnot(None)).delete()
            restrictions = {slot.date: slot.kind for slot in current_user.slots if slot.task_id is None}
            tasks = [task for project in current_user.projects for task in project.tasks]
            plan, unplaced = build_plan(tasks, current_user.work_hours_per_day, restrictions)
            for task, day, hours in plan:
                db.session.add(ScheduleSlot(user_id=current_user.id, task_id=task.id,
                                            date=day, kind="task", hours=hours))
            if unplaced:
                flash("Некоторые задачи не поместились до дедлайна или конца периода.", "warning")
            else:
                flash("Расписание построено. Задачи видны в календаре.", "success")
        db.session.commit()
        return redirect(url_for("schedule.index", _anchor="calendar"))

    today = date.today()
    try:
        selected = date.fromisoformat(request.args.get("week", today.isoformat()))
        if not 2000 <= selected.year <= 2100:
            raise ValueError
    except ValueError:
        selected = today
    monday = selected - timedelta(days=selected.weekday())
    days = [monday + timedelta(days=i) for i in range(7)]
    slots = ScheduleSlot.query.filter(ScheduleSlot.user_id == current_user.id,
                                       ScheduleSlot.date >= days[0],
                                       ScheduleSlot.date <= days[-1]).order_by(ScheduleSlot.date).all()
    calendar = [{"date": day, "label": WEEKDAYS[i],
                 "slots": [slot for slot in slots if slot.date == day]} for i, day in enumerate(days)]
    return render_template("schedule/calendar.html", calendar=calendar, today=today,
                           previous=monday - timedelta(days=7), next_week=monday + timedelta(days=7))

"""Понятные сводки для страниц приложения."""
from datetime import date, timedelta
from app.models.task_completion import TaskCompletion

STATUS_LABELS = {"Todo": "К выполнению", "In Progress": "В работе", "Done": "Выполнено"}
PRIORITY_LABELS = {"High": "Высокий", "Medium": "Средний", "Low": "Низкий"}
WEEKDAYS = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня",
          "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def russian_date(day):
    if not day:
        return "Не указан"
    year = f" {day.year}" if day.year != date.today().year else ""
    return f"{day.day} {MONTHS[day.month - 1]}{year}"


def project_summary(project, today=None):
    today = today or date.today()
    tasks = project.tasks
    done = sum(task.status == "Done" for task in tasks)
    overdue = sum(task.status != "Done" and bool(task.deadline and task.deadline < today)
                  for task in tasks)
    return {"total": len(tasks), "done": done, "overdue": overdue,
            "percent": round(done * 100 / len(tasks)) if tasks else 0,
            "plan": sum(task.estimated_hours for task in tasks),
            "fact": sum(task.actual_hours for task in tasks)}


def task_distribution(tasks, today=None):
    """Категории не пересекаются, сумма равна числу задач."""
    today = today or date.today()
    counts = {"done": 0, "overdue": 0, "work": 0, "todo": 0}
    for task in tasks:
        if task.status == "Done":
            counts["done"] += 1
        elif task.deadline and task.deadline < today:
            counts["overdue"] += 1
        elif task.status == "In Progress":
            counts["work"] += 1
        else:
            counts["todo"] += 1
    labels = {"done": "Выполнено", "overdue": "Просрочено", "work": "В работе", "todo": "К выполнению"}
    return [{"key": key, "label": labels[key], "count": count,
             "percent": round(count * 100 / len(tasks), 1) if tasks else 0}
            for key, count in counts.items()]


def activity(tasks, today=None):
    """Считает завершения по дням текущей недели, с понедельника по воскресенье."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    counts = {monday + timedelta(days=n): 0 for n in range(7)}
    for task in tasks:
        if task.completion and task.completion.completed_on in counts:
            counts[task.completion.completed_on] += 1
    return [{"date": day, "label": WEEKDAYS[day.weekday()], "count": count}
            for day, count in counts.items()]


def daily_progress(tasks, slots, today=None):
    today = today or date.today()
    planned_ids = {slot.task_id for slot in slots if slot.date == today and slot.task_id}
    planned_ids.update(task.id for task in tasks if task.deadline == today or
                       (task.completion and task.completion.completed_on == today))
    done = sum(task.id in planned_ids and task.status == "Done" for task in tasks)
    return {"total": len(planned_ids), "done": done,
            "percent": round(done * 100 / len(planned_ids)) if planned_ids else 0}


def track_completion(task, previous_status=None):
    """Запоминает дату при переходе в выполненные."""
    if task.status == "Done" and previous_status != "Done":
        task.completion = TaskCompletion(completed_on=date.today())
    elif task.status != "Done" and task.completion:
        task.completion = None

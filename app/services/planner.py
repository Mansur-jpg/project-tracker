"""Распределение незавершённых задач по доступным часам."""
from datetime import date, timedelta


def build_plan(tasks, hours_per_day, restrictions, today=None, horizon=90):
    """Возвращает список (задача, дата, часы) и список непоместившихся задач."""
    today = today or date.today()
    priority = {"High": 0, "Medium": 1, "Low": 2}
    ordered = sorted((task for task in tasks if task.status != "Done"),
                     key=lambda task: (task.deadline or date.max, priority.get(task.priority, 3)))
    used = {}
    plan, unplaced = [], []
    for task in ordered:
        remaining = max(0.0, task.estimated_hours - task.actual_hours)
        last_day = min(task.deadline or today + timedelta(days=horizon - 1),
                       today + timedelta(days=horizon - 1))
        day = today
        while remaining > 0.00001 and day <= last_day:
            kind = restrictions.get(day, "normal")
            capacity = hours_per_day * {"rest": 0, "meeting": 0.5}.get(kind, 1)
            free = max(0.0, capacity - used.get(day, 0))
            hours = min(free, remaining)
            if hours > 0:
                plan.append((task, day, round(hours, 4)))
                used[day] = used.get(day, 0) + hours
                remaining -= hours
            day += timedelta(days=1)
        if remaining > 0.00001:
            unplaced.append(task)
    return plan, unplaced

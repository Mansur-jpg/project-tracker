"""Метрики и PNG-графики для данных пользователя."""
from datetime import date
from io import BytesIO
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
import numpy as np
import pandas as pd


def risk_level(task, today=None):
    """Оценивает риск по статусу и близости дедлайна."""
    today = today or date.today()
    if task.status == "Done":
        return "Low"
    if not task.deadline:
        return "Unknown"
    days = (task.deadline - today).days
    if days < 0:
        return "Overdue"
    if days < 7:
        return "High"
    if days < 14:
        return "Medium"
    return "Low"


def task_frame(projects):
    """Преобразует задачи проектов в таблицу для анализа."""
    rows = []
    for project in projects:
        for task in project.tasks:
            rows.append({"project": project.name, "status": task.status,
                         "priority": task.priority, "risk": risk_level(task),
                         "deadline": task.deadline, "plan": task.estimated_hours,
                         "fact": task.actual_hours})
    return pd.DataFrame(rows, columns=["project", "status", "priority", "risk", "deadline", "plan", "fact"])


def chart_png(frame, kind):
    """Строит выбранный график и возвращает PNG в памяти."""
    fig = Figure(figsize=(8, 4.5), tight_layout=True)
    ax = fig.subplots()
    if frame.empty:
        ax.text(0.5, 0.5, "No data", ha="center", transform=ax.transAxes)
    elif kind in ("status", "priority", "risk"):
        pd.crosstab(frame["project"], frame[kind]).plot.bar(ax=ax)
        ax.set_ylabel("Tasks")
    elif kind == "load":
        counts = frame.dropna(subset=["deadline"]).groupby("deadline").size()
        if not counts.empty:
            counts.plot.bar(ax=ax)
        ax.set_ylabel("Tasks")
    elif kind == "hours":
        frame.groupby("project")[["plan", "fact"]].sum().plot.bar(ax=ax)
        ax.set_ylabel("Hours")
    elif kind == "overrun":
        completed = frame[frame["fact"] > 0].copy()
        if not completed.empty:
            completed["overrun"] = completed["fact"] - completed["plan"]
            completed.groupby("priority")["overrun"].mean().plot.bar(ax=ax)
        ax.set_ylabel("Hours")
    elif kind == "github":
        ax.text(0.5, 0.5, "See repository statistics on project page", ha="center",
                transform=ax.transAxes)
    ax.set_title(kind.capitalize())
    output = BytesIO()
    fig.savefig(output, format="png")
    return output.getvalue()


def summary(frame):
    if frame.empty:
        return {"total": 0, "done": 0, "overdue": 0, "high": 0, "mean_overrun": 0}
    worked = frame[frame["fact"] > 0]
    overrun = float(np.mean(worked["fact"] - worked["plan"])) if not worked.empty else 0
    return {"total": len(frame), "done": int((frame["status"] == "Done").sum()),
            "overdue": int((frame["risk"] == "Overdue").sum()),
            "high": int((frame["risk"] == "High").sum()), "mean_overrun": round(overrun, 2)}


def github_chart(projects):
    """Строит график сохранённой статистики репозиториев."""
    fig = Figure(figsize=(8, 4.5), tight_layout=True)
    ax = fig.subplots()
    rows = [{"project": p.name, "commits": p.github_stat.commits,
             "open issues": p.github_stat.open_issues} for p in projects if p.github_stat]
    if rows:
        pd.DataFrame(rows).set_index("project").plot.bar(ax=ax)
        ax.set_ylabel("Count")
    else:
        ax.text(0.5, 0.5, "No synced repositories", ha="center", transform=ax.transAxes)
    ax.set_title("GitHub statistics")
    output = BytesIO()
    fig.savefig(output, format="png")
    return output.getvalue()

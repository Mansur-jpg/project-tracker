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
    labels = {"Todo": "К выполнению", "In Progress": "В работе", "Done": "Выполнено",
              "High": "Высокий", "Medium": "Средний", "Low": "Низкий",
              "Overdue": "Просрочено", "Unknown": "Не определён"}
    titles = {"status": "Статусы задач", "priority": "Приоритеты задач",
              "risk": "Риски задач", "load": "Задачи по дедлайнам",
              "hours": "План и факт по проектам", "overrun": "Отклонение по приоритетам"}
    fig = Figure(figsize=(8, 4.5), tight_layout=True)
    ax = fig.subplots()
    if frame.empty:
        ax.text(0.5, 0.5, "Нет данных", ha="center", transform=ax.transAxes)
    elif kind in ("status", "priority", "risk"):
        table = pd.crosstab(frame["project"], frame[kind]).rename(columns=labels)
        table.plot.bar(ax=ax)
        ax.set_xlabel("Проект")
        ax.set_ylabel("Задачи")
        ax.legend(title="Категория")
    elif kind == "load":
        counts = frame.dropna(subset=["deadline"]).groupby("deadline").size()
        if not counts.empty:
            counts.plot.bar(ax=ax)
        else:
            ax.text(0.5, 0.5, "Нет дедлайнов", ha="center", transform=ax.transAxes)
        ax.set_xlabel("Дата")
        ax.set_ylabel("Задачи")
    elif kind == "hours":
        frame.groupby("project")[["plan", "fact"]].sum().rename(
            columns={"plan": "План", "fact": "Факт"}).plot.bar(ax=ax)
        ax.set_xlabel("Проект")
        ax.set_ylabel("Часы")
    elif kind == "overrun":
        worked = frame[frame["fact"] > 0].copy()
        if not worked.empty:
            worked["overrun"] = worked["fact"] - worked["plan"]
            worked.groupby("priority")["overrun"].mean().rename(index=labels).plot.bar(ax=ax)
        else:
            ax.text(0.5, 0.5, "Нет фактических часов", ha="center", transform=ax.transAxes)
        ax.set_xlabel("Приоритет")
        ax.set_ylabel("Среднее отклонение, ч")
    ax.set_title(titles.get(kind, "Аналитика"))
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
    rows = [{"Проект": p.name, "Коммиты": p.github_stat.commits,
             "Открытые задачи": p.github_stat.open_issues} for p in projects if p.github_stat]
    if rows:
        pd.DataFrame(rows).set_index("Проект").plot.bar(ax=ax)
        ax.set_ylabel("Количество")
    else:
        ax.text(0.5, 0.5, "Нет синхронизированных репозиториев", ha="center", transform=ax.transAxes)
    ax.set_title("Статистика GitHub")
    output = BytesIO()
    fig.savefig(output, format="png")
    return output.getvalue()

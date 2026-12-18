"""Дата последнего завершения задачи."""
from datetime import date
from app.extensions import db


class TaskCompletion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("task.id"), unique=True, nullable=False)
    completed_on = db.Column(db.Date, nullable=False, default=date.today)
    task = db.relationship("Task", back_populates="completion")

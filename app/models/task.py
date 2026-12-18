"""Задача внутри проекта."""
from app.extensions import db


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    estimated_hours = db.Column(db.Float, nullable=False, default=1.0)
    actual_hours = db.Column(db.Float, nullable=False, default=0.0)
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    status = db.Column(db.String(20), nullable=False, default="Todo")
    deadline = db.Column(db.Date)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    project = db.relationship("Project", back_populates="tasks")
    slots = db.relationship("ScheduleSlot", back_populates="task", cascade="all, delete-orphan")
    completion = db.relationship("TaskCompletion", back_populates="task", uselist=False, cascade="all, delete-orphan")

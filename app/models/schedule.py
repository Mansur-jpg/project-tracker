"""Календарные ограничения и запланированные часы."""
from app.extensions import db


class ScheduleSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey("task.id"))
    date = db.Column(db.Date, nullable=False)
    kind = db.Column(db.String(15), nullable=False)
    hours = db.Column(db.Float, nullable=False, default=0)
    user = db.relationship("User", back_populates="slots")
    task = db.relationship("Task", back_populates="slots")

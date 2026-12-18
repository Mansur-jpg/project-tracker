"""Проект принадлежит одному пользователю."""
from app.extensions import db


class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, default="")
    deadline = db.Column(db.Date)
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    github_url = db.Column(db.String(300))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    owner = db.relationship("User", back_populates="projects")
    tasks = db.relationship("Task", back_populates="project", cascade="all, delete-orphan")
    github_stat = db.relationship("GitHubStat", back_populates="project", uselist=False,
                                  cascade="all, delete-orphan")

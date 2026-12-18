"""Последняя сохранённая статистика репозитория."""
from app.extensions import db


class GitHubStat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), unique=True, nullable=False)
    commits = db.Column(db.Integer, default=0, nullable=False)
    open_issues = db.Column(db.Integer, default=0, nullable=False)
    last_push = db.Column(db.DateTime)
    synced_at = db.Column(db.DateTime, nullable=False)
    project = db.relationship("Project", back_populates="github_stat")

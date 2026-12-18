"""Управление проектами пользователя."""
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from app.extensions import db
from app.models import Project, GitHubStat
from app.forms.project_forms import ProjectForm
from app.services.github_client import GitHubClient, GitHubError

projects_bp = Blueprint("projects", __name__, url_prefix="/projects")


def owned_project(project_id):
    return Project.query.filter_by(id=project_id, user_id=current_user.id).first_or_404()


@projects_bp.route("/")
@login_required
def index():
    return render_template("projects/list.html", projects=current_user.projects)


@projects_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = ProjectForm()
    if form.validate_on_submit():
        project = Project(owner=current_user)
        form.populate_obj(project)
        db.session.add(project)
        db.session.commit()
        flash("Проект создан.", "success")
        return redirect(url_for("projects.detail", project_id=project.id))
    return render_template("projects/form.html", form=form, heading="Новый проект")


@projects_bp.route("/<int:project_id>")
@login_required
def detail(project_id):
    return render_template("projects/detail.html", project=owned_project(project_id))


@projects_bp.route("/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def edit(project_id):
    project = owned_project(project_id)
    form = ProjectForm(obj=project)
    if form.validate_on_submit():
        old_url = project.github_url
        form.populate_obj(project)
        if old_url != project.github_url and project.github_stat:
            db.session.delete(project.github_stat)
        db.session.commit()
        return redirect(url_for("projects.detail", project_id=project.id))
    return render_template("projects/form.html", form=form, heading="Редактирование проекта")


@projects_bp.post("/<int:project_id>/delete")
@login_required
def delete(project_id):
    db.session.delete(owned_project(project_id))
    db.session.commit()
    flash("Проект удалён.", "info")
    return redirect(url_for("projects.index"))


@projects_bp.post("/<int:project_id>/sync")
@login_required
def sync(project_id):
    from datetime import datetime, timezone
    project = owned_project(project_id)
    try:
        data = GitHubClient().fetch(project.github_url)
    except GitHubError as error:
        flash(str(error), "danger")
    else:
        stat = project.github_stat or GitHubStat(project=project)
        stat.commits = data["commits"]
        stat.open_issues = data["open_issues"]
        stat.last_push = data["last_push"]
        stat.synced_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.session.add(stat)
        db.session.commit()
        flash("Статистика обновлена.", "success")
    return redirect(url_for("projects.detail", project_id=project.id))

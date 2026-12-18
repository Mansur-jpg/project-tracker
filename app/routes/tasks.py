"""Управление задачами."""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required
from app.extensions import db
from app.models import Task
from app.forms.task_forms import TaskForm
from app.routes.projects import owned_project
from app.services.insights import track_completion

tasks_bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def owned_task(task_id):
    from flask_login import current_user
    from app.models import Project
    return Task.query.join(Project).filter(Task.id == task_id, Project.user_id == current_user.id).first_or_404()


@tasks_bp.route("/new/<int:project_id>", methods=["GET", "POST"])
@login_required
def create(project_id):
    project = owned_project(project_id)
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(project=project)
        form.populate_obj(task)
        track_completion(task)
        db.session.add(task)
        db.session.commit()
        return redirect(url_for("projects.detail", project_id=project.id))
    return render_template("tasks/form.html", form=form, heading="Новая задача")


@tasks_bp.route("/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):
    task = owned_task(task_id)
    form = TaskForm(obj=task)
    if form.validate_on_submit():
        previous = task.status
        form.populate_obj(task)
        track_completion(task, previous)
        db.session.commit()
        return redirect(url_for("projects.detail", project_id=task.project_id))
    return render_template("tasks/form.html", form=form, heading="Редактирование задачи")


@tasks_bp.post("/<int:task_id>/done")
@login_required
def done(task_id):
    task = owned_task(task_id)
    previous = task.status
    task.status = "Done"
    track_completion(task, previous)
    db.session.commit()
    return redirect(url_for("projects.detail", project_id=task.project_id))


@tasks_bp.post("/<int:task_id>/delete")
@login_required
def delete(task_id):
    task = owned_task(task_id)
    project_id = task.project_id
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for("projects.detail", project_id=project_id))

from app.models import User, Project, Task
from app.extensions import db


def register(client):
    return client.post("/auth/register", data={"username": "student", "email": "student@example.com",
                                              "password": "password123"}, follow_redirects=True)


def test_user_flow(client, app):
    assert client.get("/").status_code == 302
    assert register(client).status_code == 200
    assert client.post("/projects/new", data={"name": "Course", "priority": "High"},
                       follow_redirects=True).status_code == 200
    project = Project.query.first()
    assert project is not None
    assert client.post(f"/tasks/new/{project.id}", data={"title": "Read", "estimated_hours": "2",
                       "actual_hours": "0", "priority": "High", "status": "Todo"},
                       follow_redirects=True).status_code == 200
    task = Task.query.first()
    assert task.title == "Read"
    for path in ("/", "/projects/", "/analytics/", "/schedule/"):
        assert client.get(path).status_code == 200
    for kind in ("status", "priority", "risk", "load", "hours", "overrun", "github"):
        assert client.get(f"/analytics/chart/{kind}.png").status_code == 200
    assert client.post("/schedule/", data={"action": "plan"}, follow_redirects=True).status_code == 200
    assert client.post(f"/tasks/{task.id}/done", follow_redirects=True).status_code == 200
    assert task.status == "Done"
    assert client.post("/auth/logout").status_code == 302


def test_project_is_private(client, app):
    register(client)
    owner = User(username="other", email="other@example.com")
    owner.set_password("password123")
    project = Project(name="Private", owner=owner)
    db.session.add(owner)
    db.session.commit()
    assert client.get(f"/projects/{project.id}").status_code == 404
    assert client.post(f"/projects/{project.id}/delete").status_code == 404

def test_completion_and_new_views(client, app):
    from datetime import date
    from app.models import TaskCompletion
    register(client)
    client.post("/projects/new", data={"name": "Design", "priority": "Medium"})
    project = Project.query.filter_by(name="Design").first()
    client.post(f"/tasks/new/{project.id}", data={"title": "Sketch", "estimated_hours": "2",
                "actual_hours": "0", "priority": "Medium", "status": "Todo",
                "deadline": date.today().isoformat()})
    task = Task.query.filter_by(title="Sketch").first()
    client.post(f"/tasks/{task.id}/done", follow_redirects=True)
    assert TaskCompletion.query.filter_by(task_id=task.id).one().completed_on == date.today()
    assert "100%" in client.get("/").get_data(as_text=True)
    assert "Активность за 7 дней" in client.get("/analytics/").get_data(as_text=True)
    assert "Готовность проектов" in client.get("/analytics/").get_data(as_text=True)
    assert "Календарь на неделю" in client.get("/schedule/").get_data(as_text=True)
    assert client.get("/schedule/?week=invalid").status_code == 200
    assert client.get("/auth/account").status_code == 200
    assert client.post("/auth/account", data={"username": "Student 2", "work_hours_per_day": "5"},
                       follow_redirects=True).status_code == 200
    assert User.query.first().work_hours_per_day == 5


def test_reopen_removes_completion(client, app):
    register(client)
    client.post("/projects/new", data={"name": "Work", "priority": "Medium"})
    project = Project.query.filter_by(name="Work").one()
    client.post(f"/tasks/new/{project.id}", data={"title": "Task", "estimated_hours": "1",
                "actual_hours": "1", "priority": "Low", "status": "Done"})
    task = Task.query.filter_by(title="Task").one()
    assert task.completion is not None
    client.post(f"/tasks/{task.id}/edit", data={"title": "Task", "estimated_hours": "1",
                "actual_hours": "0", "priority": "Low", "status": "Todo"})
    assert task.completion is None

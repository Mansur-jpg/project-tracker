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

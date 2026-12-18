from app.extensions import db
from app.models import User, Project, Task


def test_password_and_relationships(app):
    user = User(username="student", email="student@example.com")
    user.set_password("password123")
    project = Project(name="Course", owner=user)
    task = Task(title="Read", project=project, estimated_hours=2)
    db.session.add(user)
    db.session.commit()
    assert user.check_password("password123")
    assert not user.check_password("wrong")
    assert user.projects[0].tasks[0].id == task.id
    db.session.delete(project)
    db.session.commit()
    assert db.session.get(Task, task.id) is None

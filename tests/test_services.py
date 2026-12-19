from datetime import date, timedelta
from types import SimpleNamespace
import pytest
from app.services.planner import build_plan
from app.services.analyzer import risk_level, task_frame, chart_png, github_chart
from app.services.github_client import GitHubClient, GitHubError
from app.services.insights import activity


def test_activity_uses_monday_to_sunday():
    # Неделя пересекает границу года.
    today = date(2027, 1, 3)
    tasks = [SimpleNamespace(completion=SimpleNamespace(completed_on=day)) for day in
             (date(2026, 12, 27), date(2026, 12, 28), today)]
    days = activity(tasks, today)
    assert [day["label"] for day in days] == ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    assert days[0]["date"] == date(2026, 12, 28)
    assert days[-1]["date"] == today
    assert [day["count"] for day in days] == [1, 0, 0, 0, 0, 0, 1]


def test_activity_on_monday_starts_new_week():
    monday = date(2027, 1, 4)
    days = activity([], monday)
    assert days[0]["date"] == monday
    assert days[-1]["date"] == date(2027, 1, 10)


def test_plan_respects_capacity_and_deadline():
    today = date(2026, 1, 1)
    task = SimpleNamespace(status="Todo", priority="High", deadline=today + timedelta(days=2),
                           estimated_hours=5, actual_hours=0)
    plan, unplaced = build_plan([task], 4, {today: "rest", today + timedelta(days=1): "meeting"}, today)
    assert [hours for _, _, hours in plan] == [2, 3]
    assert not unplaced
    task.estimated_hours = 9
    assert build_plan([task], 4, {}, today, horizon=1)[1] == [task]


def test_risk_and_charts():
    task = SimpleNamespace(status="Todo", deadline=date.today() - timedelta(days=1),
                           priority="High", estimated_hours=2, actual_hours=3)
    assert risk_level(task) == "Overdue"
    project = SimpleNamespace(name="Course", tasks=[task], github_stat=None)
    frame = task_frame([project])
    for kind in ("status", "priority", "risk", "load", "hours", "overrun"):
        assert chart_png(frame, kind).startswith(bytes([137, 80, 78, 71]))
    assert github_chart([project]).startswith(bytes([137, 80, 78, 71]))


def test_github_rejects_invalid_url():
    with pytest.raises(GitHubError):
        GitHubClient().fetch("https://example.com/a/b")


def test_github_fetch_and_rate_limit(monkeypatch):
    from unittest.mock import Mock
    import requests

    def response(payload, status=200, links=None):
        result = Mock(status_code=status, headers={}, links=links or {})
        result.json.return_value = payload
        if status >= 400:
            result.raise_for_status.side_effect = requests.HTTPError()
        return result

    replies = iter([
        response({"size": 10, "pushed_at": "2026-01-01T00:00:00Z"}),
        response([{}], links={"last": {"url": "https://api.github.com/commits?page=42"}}),
        response({"total_count": 3}),
    ])
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: next(replies))
    data = GitHubClient(token="").fetch("https://github.com/example/repo")
    assert data["commits"] == 42
    assert data["open_issues"] == 3
    assert data["last_push"].year == 2026
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: response({}, 429))
    with pytest.raises(GitHubError, match="Лимит"):
        GitHubClient(token="").fetch("https://github.com/example/repo")

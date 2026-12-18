"""Чтение публичной статистики через GitHub REST API."""
import os
import re
from datetime import datetime
from urllib.parse import urlparse
import requests


class GitHubError(Exception):
    """Ошибка, которую можно показать пользователю."""


class GitHubClient:
    def __init__(self, token=None):
        self.token = token if token is not None else os.getenv("GITHUB_TOKEN", "")

    def fetch(self, url):
        parsed = urlparse(url or "")
        parts = parsed.path.strip("/").split("/")
        if (parsed.scheme != "https" or parsed.netloc.lower() != "github.com"
                or len(parts) != 2 or parsed.query or parsed.fragment):
            raise GitHubError("Укажите ссылку вида https://github.com/owner/repository.")
        owner, repo = parts[0], parts[1].removesuffix(".git")
        if not all(re.fullmatch(r"[A-Za-z0-9_.-]+", part) and part not in (".", "..")
                   for part in (owner, repo)):
            raise GitHubError("Некорректное имя репозитория.")
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        base = f"https://api.github.com/repos/{owner}/{repo}"

        def get(address, **kwargs):
            response = requests.get(address, headers=headers, timeout=10, **kwargs)
            if response.status_code == 404:
                raise GitHubError("Репозиторий не найден или недоступен.")
            if response.status_code == 429 or (response.status_code == 403 and
                                               response.headers.get("X-RateLimit-Remaining") == "0"):
                raise GitHubError("Лимит GitHub API исчерпан. Попробуйте позже.")
            response.raise_for_status()
            return response

        try:
            info = get(base).json()
            if info.get("size") == 0:
                commits = 0
            else:
                response = get(base + "/commits", params={"per_page": 1})
                last = response.links.get("last", {}).get("url", "")
                match = re.search(r"[?&]page=(\d+)", last)
                commits = int(match.group(1)) if match else len(response.json())
            issues = get("https://api.github.com/search/issues",
                         params={"q": f"repo:{owner}/{repo} is:issue is:open", "per_page": 1}).json()
            pushed = info.get("pushed_at")
            return {"commits": commits, "open_issues": issues["total_count"],
                    "last_push": datetime.strptime(pushed, "%Y-%m-%dT%H:%M:%SZ") if pushed else None}
        except (requests.RequestException, ValueError, KeyError) as error:
            raise GitHubError("Не удалось получить данные GitHub. Проверьте сеть и ссылку.") from error

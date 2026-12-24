import json
from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "search_ayeshha-ak.json"


@pytest.fixture
def fixture_path() -> Path:
    """A real /search/issues response for ayeshha-ak (11 pull requests: 9 merged, 2 open)."""
    return FIXTURE


@pytest.fixture
def search_response() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def make_item(number: int, state: str = "open", merged_at=None, draft=False, repo="octo/demo") -> dict:
    """A minimal search item, for statuses the real fixture doesn't contain."""
    return {
        "number": number,
        "title": f"Change {number}",
        "html_url": f"https://github.com/{repo}/pull/{number}",
        "state": state,
        "draft": draft,
        "created_at": "2026-01-02T03:04:05Z",
        "closed_at": "2026-01-03T00:00:00Z" if state == "closed" else None,
        "repository_url": f"https://api.github.com/repos/{repo}",
        "pull_request": {"merged_at": merged_at},
    }

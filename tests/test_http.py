import io
import json
import urllib.error

import pytest

from prtrack import client
from prtrack.client import GitHubError, http_fetch


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_token_is_sent_when_set(monkeypatch):
    seen = {}

    def urlopen(request, timeout):
        seen["auth"] = request.get_header("Authorization")
        return FakeResponse(b'{"items": []}')

    monkeypatch.setenv("GITHUB_TOKEN", "abc123")
    monkeypatch.setattr(client.urllib.request, "urlopen", urlopen)
    assert http_fetch("https://api.github.com/x") == {"items": []}
    assert seen["auth"] == "Bearer abc123"


def test_rate_limit_error_suggests_a_token(monkeypatch):
    def urlopen(request, timeout):
        body = io.BytesIO(json.dumps({"message": "API rate limit exceeded"}).encode())
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, body)

    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setattr(client.urllib.request, "urlopen", urlopen)
    with pytest.raises(GitHubError, match="403: API rate limit exceeded .*GITHUB_TOKEN"):
        http_fetch("https://api.github.com/x")


def test_network_failure_is_a_github_error(monkeypatch):
    def urlopen(request, timeout):
        raise urllib.error.URLError("no route to host")

    monkeypatch.setattr(client.urllib.request, "urlopen", urlopen)
    with pytest.raises(GitHubError, match="could not reach the GitHub API: no route to host"):
        http_fetch("https://api.github.com/x")

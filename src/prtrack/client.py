"""A small GitHub search client using only the standard library."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from typing import Any

from .models import PullRequest

API_URL = os.environ.get("PRTRACK_API_URL", "https://api.github.com")
PER_PAGE = 100
# The search API returns at most 1,000 results for any query.
MAX_PAGES = 10

Fetch = Callable[[str], dict[str, Any]]


class GitHubError(RuntimeError):
    """The GitHub API returned an error, such as a rate limit or an unknown user."""


def http_fetch(url: str) -> dict[str, Any]:
    """GET a URL and decode the JSON body. Uses ``GITHUB_TOKEN`` when it is set."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "prtrack",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        detail = _error_message(e)
        if e.code in (403, 429):
            detail += " (rate limited: set GITHUB_TOKEN to raise the limit)"
        raise GitHubError(f"GitHub API returned {e.code}: {detail}") from e
    except urllib.error.URLError as e:
        raise GitHubError(f"could not reach the GitHub API: {e.reason}") from e


def _error_message(error: urllib.error.HTTPError) -> str:
    try:
        return json.load(error).get("message", error.reason)
    except (ValueError, AttributeError):
        return str(error.reason)


def search_url(author: str, page: int) -> str:
    query = urllib.parse.quote(f"is:pr author:{author}")
    return f"{API_URL}/search/issues?q={query}&sort=created&order=desc&per_page={PER_PAGE}&page={page}"


def fetch_pull_requests(author: str, fetch: Fetch = http_fetch) -> Iterator[PullRequest]:
    """Yield every pull request opened by ``author``, newest first.

    ``fetch`` is injectable so tests can run offline against saved responses.
    """
    seen = 0
    for page in range(1, MAX_PAGES + 1):
        data = fetch(search_url(author, page))
        items = data.get("items", [])
        for item in items:
            yield PullRequest.from_search_item(item)
        seen += len(items)
        if len(items) < PER_PAGE or seen >= data.get("total_count", 0):
            return

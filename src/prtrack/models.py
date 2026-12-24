"""Data model for a pull request returned by the GitHub search API."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any


class Status(str, Enum):
    """Where a pull request stands. ``MERGED`` and ``CLOSED`` are both closed on GitHub."""

    OPEN = "open"
    DRAFT = "draft"
    MERGED = "merged"
    CLOSED = "closed"


@dataclass(frozen=True)
class PullRequest:
    repo: str  # "owner/name"
    number: int
    title: str
    url: str
    status: Status
    created_at: datetime
    closed_at: datetime | None

    @property
    def owner(self) -> str:
        return self.repo.split("/", 1)[0]

    @classmethod
    def from_search_item(cls, item: dict[str, Any]) -> PullRequest:
        """Build a PullRequest from one item of ``GET /search/issues``.

        A merged PR has ``state == "closed"`` and a ``pull_request.merged_at`` timestamp;
        a closed-but-not-merged PR has no ``merged_at``.
        """
        if "pull_request" not in item:
            raise ValueError(f"item {item.get('html_url', '?')} is an issue, not a pull request")
        # repository_url looks like https://api.github.com/repos/<owner>/<name>
        repo = "/".join(item["repository_url"].rstrip("/").split("/")[-2:])
        merged_at = item["pull_request"].get("merged_at")
        if merged_at:
            status = Status.MERGED
        elif item["state"] == "closed":
            status = Status.CLOSED
        elif item.get("draft"):
            status = Status.DRAFT
        else:
            status = Status.OPEN
        return cls(
            repo=repo,
            number=int(item["number"]),
            title=item["title"].strip(),
            url=item["html_url"],
            status=status,
            created_at=_parse_time(item["created_at"]),
            closed_at=_parse_time(merged_at or item.get("closed_at")),
        )


def _parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    # GitHub uses ISO 8601 with a trailing "Z" for UTC.
    return datetime.fromisoformat(value.replace("Z", "+00:00"))

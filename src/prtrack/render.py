"""Turn pull requests into a terminal table, a summary, JSON or Markdown."""

from __future__ import annotations

import json
from collections import Counter
from collections.abc import Iterable, Sequence

from .models import PullRequest, Status

STATUS_ORDER = (Status.MERGED, Status.OPEN, Status.DRAFT, Status.CLOSED)
STATUS_ICON = {Status.MERGED: "✅", Status.OPEN: "🟢", Status.DRAFT: "📝", Status.CLOSED: "❌"}


def table(prs: Sequence[PullRequest], width: int = 60) -> str:
    """A plain-text table that fits a terminal."""
    if not prs:
        return "No pull requests found."
    rows = [
        (pr.status.value, f"{pr.repo}#{pr.number}", _shorten(pr.title, width), pr.created_at.date().isoformat())
        for pr in prs
    ]
    header = ("STATUS", "PULL REQUEST", "TITLE", "OPENED")
    widths = [max(len(str(col)) for col in column) for column in zip(header, *rows, strict=True)]
    lines = ["  ".join(cell.ljust(w) for cell, w in zip(row, widths, strict=True)).rstrip() for row in (header, *rows)]
    lines.insert(1, "  ".join("-" * w for w in widths))
    return "\n".join(lines)


def summary(prs: Sequence[PullRequest]) -> str:
    """Counts by status, then merged pull requests per repository."""
    counts = Counter(pr.status for pr in prs)
    repos = {pr.repo for pr in prs}
    lines = [f"{len(prs)} pull requests in {len(repos)} repositories"]
    lines += [f"  {status.value:<7} {counts[status]}" for status in STATUS_ORDER if counts[status]]
    merged = Counter(pr.repo for pr in prs if pr.status is Status.MERGED)
    if merged:
        lines += ["", f"Merged into {len(merged)} repositories:"]
        lines += [f"  {repo:<45} {n}" for repo, n in sorted(merged.items(), key=lambda kv: (-kv[1], kv[0]))]
    return "\n".join(lines)


def as_json(prs: Iterable[PullRequest]) -> str:
    return json.dumps(
        [
            {
                "repo": pr.repo,
                "number": pr.number,
                "title": pr.title,
                "url": pr.url,
                "status": pr.status.value,
                "created_at": pr.created_at.isoformat(),
                "closed_at": pr.closed_at.isoformat() if pr.closed_at else None,
            }
            for pr in prs
        ],
        indent=2,
        ensure_ascii=False,
    )


def markdown(prs: Sequence[PullRequest]) -> str:
    """A Markdown table, ready to paste into a profile README."""
    if not prs:
        return "_No pull requests yet._"
    lines = ["| Project | Pull request | Status |", "| --- | --- | --- |"]
    for pr in sorted(prs, key=lambda p: (STATUS_ORDER.index(p.status), p.repo, -p.number)):
        title = pr.title.replace("|", "\\|")
        project = f"[{pr.repo}](https://github.com/{pr.repo})"
        lines.append(f"| {project} | [{title}]({pr.url}) | {STATUS_ICON[pr.status]} {pr.status.value} |")
    return "\n".join(lines)


def _shorten(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"

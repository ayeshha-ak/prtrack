"""Command-line interface: ``prtrack <user> [--status ...] [--format ...]``."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__, render
from .client import GitHubError, fetch_pull_requests
from .models import PullRequest, Status

FORMATS = {
    "table": render.table,
    "summary": render.summary,
    "json": render.as_json,
    "markdown": render.markdown,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prtrack",
        description="Track the pull requests a GitHub user has opened, across every repository.",
    )
    parser.add_argument("user", help="GitHub username, e.g. ayeshha-ak")
    parser.add_argument(
        "-s",
        "--status",
        action="append",
        choices=[s.value for s in Status],
        help="only show these statuses (repeatable; default: all)",
    )
    parser.add_argument("-f", "--format", choices=FORMATS, default="table", help="output format (default: table)")
    parser.add_argument(
        "--exclude-own",
        action="store_true",
        help="leave out pull requests to the user's own repositories",
    )
    parser.add_argument(
        "--from-file",
        type=Path,
        metavar="JSON",
        help="read a saved /search/issues response instead of calling the API",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def load(args: argparse.Namespace) -> list[PullRequest]:
    if args.from_file:
        saved = json.loads(args.from_file.read_text(encoding="utf-8"))
        return list(fetch_pull_requests(args.user, fetch=lambda _url: saved))
    return list(fetch_pull_requests(args.user))


def select(prs: list[PullRequest], args: argparse.Namespace) -> list[PullRequest]:
    if args.status:
        wanted = {Status(s) for s in args.status}
        prs = [pr for pr in prs if pr.status in wanted]
    if args.exclude_own:
        prs = [pr for pr in prs if pr.owner.lower() != args.user.lower()]
    return prs


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        prs = select(load(args), args)
    except GitHubError as e:
        print(f"prtrack: {e}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as e:
        print(f"prtrack: could not read pull requests: {e}", file=sys.stderr)
        return 1
    print(FORMATS[args.format](prs))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

# prtrack

[![CI](https://github.com/ayeshha-ak/prtrack/actions/workflows/ci.yml/badge.svg)](https://github.com/ayeshha-ak/prtrack/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

**Track every pull request you've opened on GitHub, across all repositories, from one command.**

When you contribute to open source, your pull requests end up spread over many projects. `prtrack` asks the GitHub
search API for every PR you've opened and tells you which are merged, which are still open and which were closed.
It can also print a Markdown table to paste into your profile README.

```text
$ prtrack ayeshha-ak --format summary
11 pull requests in 10 repositories
  merged  9
  open    2

Merged into 8 repositories:
  esploro-group/lexcore                         2
  cryptuon/datamgmtnode                         1
  cryptuon/solanalm                             1
  ...
```

## Features

- **One command, every repository.** Uses GitHub's search API (`is:pr author:<user>`) and follows pagination.
- **Real status.** Tells *merged* apart from *closed without merging*, and marks drafts.
- **Four output formats:** a terminal table, a summary, JSON for scripts, and Markdown for READMEs.
- **Filters:** by status (`-s merged -s open`) and `--exclude-own` to show only contributions to other people's projects.
- **No dependencies.** Standard library only (`urllib`, `argparse`, `dataclasses`).
- **Tested offline.** The test suite runs against a saved API response, so it needs no network or token.

## Installation

Requires Python 3.10 or newer.

```bash
git clone https://github.com/ayeshha-ak/prtrack.git
cd prtrack
pip install .
```

## Usage

```bash
prtrack <github-username>                    # table of all pull requests
prtrack <github-username> -s merged          # only merged ones
prtrack <github-username> -f summary         # counts per status and repository
prtrack <github-username> -f markdown        # Markdown table for a README
prtrack <github-username> -f json > prs.json # machine-readable output
prtrack <github-username> --exclude-own      # skip PRs to your own repositories
```

| Option | Meaning |
| --- | --- |
| `-s`, `--status` | `open`, `draft`, `merged` or `closed`. Repeat to combine. |
| `-f`, `--format` | `table` (default), `summary`, `json` or `markdown`. |
| `--exclude-own` | Leave out pull requests to repositories owned by the user. |
| `--from-file FILE` | Read a saved `/search/issues` JSON response instead of calling the API. |

### Rate limits

Without a token, GitHub allows 10 search requests a minute, which is plenty for personal use. To raise the limit, set a
[personal access token](https://github.com/settings/tokens) (no scopes needed for public data):

```bash
export GITHUB_TOKEN=<your token>
```

## How it works

```text
cli.py      parse arguments, filter, choose a renderer
client.py   build the search URL, follow pages, handle API errors
models.py   turn a search item into a PullRequest with a Status
render.py   table / summary / JSON / Markdown output
```

A pull request's status comes from three fields of the search result: `state`, `draft` and
`pull_request.merged_at`. A closed pull request with a `merged_at` timestamp is **merged**; without one it was
**closed** unmerged.

The API call is injected into `fetch_pull_requests()`, so the tests replace it with a function that returns a
saved response (`tests/fixtures/search_ayeshha-ak.json`).

## Development

```bash
pip install -e ".[dev]"
pytest --cov=prtrack      # tests and coverage
ruff check . && ruff format --check .
```

GitHub Actions runs the linter and the tests on Python 3.10 to 3.13 for every push and pull request.

## Possible next steps

- Show review state (approved, changes requested) for open pull requests.
- A `--since` filter for a date range.
- A GitHub Action that keeps a profile README table up to date.

## About

Built by [Ayesha Kanwal](https://github.com/ayeshha-ak) to keep track of her own open-source contributions.
Developed with the help of an AI coding assistant; the design, tests and code were reviewed and run by the author.

Released under the [MIT License](LICENSE).

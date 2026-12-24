import json

import pytest

from prtrack.cli import main


def run(capsys, *args):
    code = main(list(args))
    out, err = capsys.readouterr()
    return code, out, err


def test_table_lists_every_pull_request(capsys, fixture_path):
    code, out, _ = run(capsys, "ayeshha-ak", "--from-file", str(fixture_path))
    assert code == 0
    assert out.splitlines()[0].split() == ["STATUS", "PULL", "REQUEST", "TITLE", "OPENED"]
    assert "esploro-group/lexcore#134" in out
    assert len(out.strip().splitlines()) == 2 + 11  # header, rule, 11 rows


def test_status_filter_keeps_only_merged(capsys, fixture_path):
    code, out, _ = run(capsys, "ayeshha-ak", "--from-file", str(fixture_path), "-s", "merged", "-f", "json")
    data = json.loads(out)
    assert code == 0
    assert len(data) == 9
    assert {pr["status"] for pr in data} == {"merged"}


def test_summary_counts_statuses_and_repositories(capsys, fixture_path):
    _, out, _ = run(capsys, "ayeshha-ak", "--from-file", str(fixture_path), "-f", "summary")
    assert out.startswith("11 pull requests in 10 repositories")
    assert "merged  9" in out
    assert "open    2" in out
    assert "Merged into 8 repositories:" in out


def test_markdown_lists_merged_first_and_escapes_pipes(capsys, fixture_path):
    _, out, _ = run(capsys, "ayeshha-ak", "--from-file", str(fixture_path), "-f", "markdown")
    lines = out.strip().splitlines()
    assert lines[0] == "| Project | Pull request | Status |"
    assert "✅ merged" in lines[2]
    assert "🟢 open" in lines[-1]


def test_exclude_own_drops_the_users_repositories(capsys, tmp_path):
    saved = {
        "total_count": 2,
        "items": [
            {
                "number": n,
                "title": "t",
                "html_url": f"https://github.com/{repo}/pull/{n}",
                "state": "open",
                "created_at": "2026-01-01T00:00:00Z",
                "repository_url": f"https://api.github.com/repos/{repo}",
                "pull_request": {"merged_at": None},
            }
            for n, repo in [(1, "Ayeshha-AK/site"), (2, "octo/lib")]
        ],
    }
    path = tmp_path / "saved.json"
    path.write_text(json.dumps(saved))
    _, out, _ = run(capsys, "ayeshha-ak", "--from-file", str(path), "--exclude-own", "-f", "json")
    assert [pr["repo"] for pr in json.loads(out)] == ["octo/lib"]


def test_unreadable_file_is_an_error_not_a_traceback(capsys, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    code, _, err = run(capsys, "ayeshha-ak", "--from-file", str(bad))
    assert code == 1
    assert err.startswith("prtrack: could not read pull requests:")


def test_unknown_status_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["ayeshha-ak", "-s", "pending"])
    assert exc.value.code == 2

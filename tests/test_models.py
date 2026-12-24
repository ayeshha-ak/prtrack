from datetime import datetime, timezone

import pytest

from prtrack.models import PullRequest, Status

from .conftest import make_item


@pytest.mark.parametrize(
    ("item", "status"),
    [
        (make_item(1, state="open"), Status.OPEN),
        (make_item(2, state="open", draft=True), Status.DRAFT),
        (make_item(3, state="closed", merged_at="2026-01-03T00:00:00Z"), Status.MERGED),
        (make_item(4, state="closed"), Status.CLOSED),
    ],
)
def test_status_comes_from_state_draft_and_merged_at(item, status):
    assert PullRequest.from_search_item(item).status is status


def test_fields_are_parsed_from_a_real_item(search_response):
    pr = PullRequest.from_search_item(search_response["items"][0])
    assert pr.repo == "esploro-group/lexcore"
    assert pr.owner == "esploro-group"
    assert pr.number == 134
    assert pr.status is Status.MERGED
    assert pr.created_at == datetime(2026, 12, 23, 13, 44, 42, tzinfo=timezone.utc)
    assert pr.closed_at == datetime(2026, 12, 23, 13, 46, 38, tzinfo=timezone.utc)


def test_open_pull_request_has_no_closed_at():
    assert PullRequest.from_search_item(make_item(5)).closed_at is None


def test_an_issue_is_rejected():
    item = make_item(6)
    del item["pull_request"]
    with pytest.raises(ValueError, match="not a pull request"):
        PullRequest.from_search_item(item)

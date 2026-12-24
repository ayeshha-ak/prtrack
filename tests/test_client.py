from urllib.parse import parse_qs, urlparse

from prtrack.client import PER_PAGE, fetch_pull_requests, search_url

from .conftest import make_item


def test_search_url_queries_pull_requests_by_author():
    query = parse_qs(urlparse(search_url("ayeshha-ak", 2)).query)
    assert query["q"] == ["is:pr author:ayeshha-ak"]
    assert query["page"] == ["2"]
    assert query["per_page"] == [str(PER_PAGE)]


def test_single_page_is_fetched_once(search_response):
    calls = []

    def fetch(url):
        calls.append(url)
        return search_response

    prs = list(fetch_pull_requests("ayeshha-ak", fetch=fetch))
    assert len(prs) == 11
    assert len(calls) == 1


def test_pages_are_followed_until_total_count():
    pages = {
        1: {"total_count": PER_PAGE + 1, "items": [make_item(n) for n in range(PER_PAGE)]},
        2: {"total_count": PER_PAGE + 1, "items": [make_item(PER_PAGE)]},
    }

    def fetch(url):
        page = int(parse_qs(urlparse(url).query)["page"][0])
        return pages[page]

    assert len(list(fetch_pull_requests("octo", fetch=fetch))) == PER_PAGE + 1


def test_empty_result_yields_nothing():
    assert list(fetch_pull_requests("nobody", fetch=lambda _: {"total_count": 0, "items": []})) == []

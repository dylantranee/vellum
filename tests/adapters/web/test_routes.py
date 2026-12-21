"""The route table of the redesign (frozen contract): which page each path serves,
its tab title and ``data-page``, and the 404 handler's reach."""

import re

import pytest

PAGES = [
    ("/", "Vellum", "landing"),
    ("/playground", "Playground - Vellum", "playground"),
    ("/docs", "Docs - Vellum", "docs"),
    ("/no-such-page", "Page not found - Vellum", "not-found"),
    ("/static/no-such-file.js", "Page not found - Vellum", "not-found"),
]


def _title(html: str) -> str:
    return re.search(r"<title>(.*?)</title>", html, re.S).group(1)


def _data_page(html: str) -> str:
    return re.search(r'<html[^>]*\sdata-page="([^"]+)"', html).group(1)


@pytest.mark.xfail(strict=True, reason="red: routes not built yet")
def test_the_playground_moved_to_slash_playground(client):
    playground = client.get("/playground")
    landing = client.get("/")

    assert playground.status_code == 200
    assert 'id="editor"' in playground.text
    assert 'id="editor"' not in landing.text


@pytest.mark.xfail(strict=True, reason="red: routes not built yet")
@pytest.mark.parametrize(("path", "title", "page"), PAGES)
def test_each_route_serves_its_page_with_its_tab_title(client, path, title, page):
    response = client.get(path)

    assert response.status_code == (404 if page == "not-found" else 200)
    assert response.headers["content-type"].startswith("text/html")
    assert _title(response.text) == title
    assert _data_page(response.text) == page


@pytest.mark.xfail(strict=True, reason="red: routes not built yet")
def test_a_wrong_method_on_the_api_stays_json(client):
    response = client.get("/compile")

    assert response.status_code == 405
    assert response.headers["content-type"].startswith("application/json")

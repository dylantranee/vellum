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


def test_the_playground_moved_to_slash_playground(client):
    playground = client.get("/playground")
    landing = client.get("/")

    assert playground.status_code == 200
    assert 'id="editor"' in playground.text
    assert 'id="editor"' not in landing.text


@pytest.mark.parametrize(("path", "title", "page"), PAGES)
def test_each_route_serves_its_page_with_its_tab_title(client, path, title, page):
    response = client.get(path)

    assert response.status_code == (404 if page == "not-found" else 200)
    assert response.headers["content-type"].startswith("text/html")
    assert _title(response.text) == title
    assert _data_page(response.text) == page


def test_healthz_answers_ok(client):
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_a_wrong_method_on_the_api_stays_json(client):
    response = client.get("/compile")

    assert response.status_code == 405
    assert response.headers["content-type"].startswith("application/json")


DESCRIPTION = "Write C4 context, container and component diagrams as text. Vellum sizes the boxes and routes the arrows."
HTML_PAGES = [(path, title) for path, title, _ in PAGES]


def _meta(html: str, attribute: str, name: str) -> str:
    match = re.search(rf'<meta {attribute}="{re.escape(name)}" content="([^"]*)"', html)
    assert match, f"no <meta {attribute}={name!r}>"
    return match.group(1)


@pytest.mark.parametrize(("path", "title"), HTML_PAGES)
def test_each_page_carries_the_description_preview_and_icons(client, path, title):
    html = client.get(path).text

    assert _meta(html, "name", "description") == DESCRIPTION
    assert _meta(html, "property", "og:description") == DESCRIPTION
    assert _meta(html, "property", "og:title") == title
    assert _meta(html, "property", "og:image") == "http://testserver/static/og.png"
    assert re.search(r'<link rel="icon" href="/static/favicon\.svg"', html)
    assert re.search(r'<link rel="icon" href="/static/favicon-16\.png"[^>]*sizes="16x16"', html)
    assert re.search(r'<link rel="apple-touch-icon" href="/static/apple-touch-icon\.png"', html)


# The playground replaces the nav pill with its own top pill (design.md,
# "Playground"): the wordmark links home and Docs and GitHub sit in More.
@pytest.mark.parametrize("path", ["/", "/docs", "/no-such-page"])
def test_each_page_but_the_playground_has_the_site_nav(client, path):
    html = client.get(path).text

    nav = re.search(r'<nav[^>]*aria-label="Site"[^>]*>(.*?)</nav>', html, re.S)
    assert nav, "no Site nav"
    links = set(re.findall(r'<a[^>]*\shref="([^"]*)"', nav.group(1)))
    assert links == {"/", "/playground", "/docs", "https://github.com/dylantranee/vellum"}
    assert 'aria-label="Vellum on GitHub"' in nav.group(1)


def test_the_playground_pill_links_home_and_reaches_docs_and_github(client):
    html = client.get("/playground").text

    assert re.search(r'<a class="wordmark" href="/"', html)
    more = re.search(r'<div id="more-menu"[^>]*>(.*?)</div>', html, re.S).group(1)
    assert 'href="/docs"' in more
    assert 'href="https://github.com/dylantranee/vellum"' in more

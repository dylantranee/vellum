"""GET /docs: the language reference page (pages track).

The page renders docs/language.md itself, so it cannot drift from the language
(tests/adapters/antlr/test_language_catalog.py keeps that file complete).
"""

import re
from pathlib import Path

import pytest

from vellum.adapters.web.docs import render_docs
from vellum.bootstrap import REPO_URL

LANGUAGE_MD = (Path(__file__).parents[3] / "docs" / "language.md").read_text(encoding="utf-8")
REPO = "https://example.test/vellum"


def _h2_titles(markdown: str) -> list[str]:
    return re.findall(r"^## (.+)$", markdown, re.M)


def test_the_contents_are_the_h2_headings_of_language_md_with_their_ids():
    page = render_docs(LANGUAGE_MD, REPO)

    assert [title for _id, title in page.contents] == _h2_titles(LANGUAGE_MD)
    for id_, title in page.contents:
        assert f'<h2 id="{id_}">{title}</h2>' in page.html


def test_heading_ids_are_lowercase_words_joined_by_hyphens():
    page = render_docs("## Statements\n\n## When errors are reported\n", REPO)

    assert page.contents == [
        ("statements", "Statements"),
        ("when-errors-are-reported", "When errors are reported"),
    ]


def test_the_markdown_title_is_dropped():
    page = render_docs("# Vellum language reference\n\nIntro.\n\n## Statements\n", REPO)

    assert "<h1" not in page.html
    assert "Vellum language reference" not in page.html
    assert "<p>Intro.</p>" in page.html


def test_relative_links_go_to_the_playground_or_the_repository():
    markdown = (
        "See [`examples/mangahub.c4`](../examples/mangahub.c4) and\n"
        "[the grammar](../vellum/adapters/antlr/Vellum.g4).\n"
    )

    html = render_docs(markdown, REPO).html

    assert '<a href="/playground"><code>examples/mangahub.c4</code></a>' in html
    assert '<a href="https://example.test/vellum/blob/main/vellum/adapters/antlr/Vellum.g4">the grammar</a>' in html


def test_each_table_scrolls_sideways_in_its_own_focusable_region():
    markdown = "| A | B |\n|---|---|\n| 1 | 2 |\n"

    html = render_docs(markdown, REPO).html

    assert re.search(r'<div class="table-scroll" tabindex="0">\s*<table>', html)
    assert re.search(r"</table>\s*</div>", html)


def test_the_docs_page_has_the_heading_contents_and_the_reference(client):
    html = client.get("/docs").text

    assert "<h1>Language reference</h1>" in html
    contents = re.search(r'<nav class="contents" aria-label="Contents">(.*?)</nav>', html, re.S).group(1)
    titles = re.findall(r'<a href="#[^"]+">([^<]+)</a>', contents)
    assert titles == _h2_titles(LANGUAGE_MD)
    assert '<h2 id="attributes">Attributes</h2>' in html


def test_every_link_on_the_docs_page_is_absolute_or_an_anchor_that_exists(client):
    html = client.get("/docs").text
    body = re.search(r"<body.*</body>", html, re.S).group(0)
    page = re.sub(r'<nav class="site-nav".*?</nav>', "", body, flags=re.S)
    ids = set(re.findall(r'\sid="([^"]+)"', html))

    hrefs = re.findall(r'<a [^>]*href="([^"]+)"', page)
    assert any(href.startswith("#") for href in hrefs)
    for href in hrefs:
        if href.startswith("#"):
            assert href[1:] in ids, href
        else:
            assert href == "/playground" or href.startswith(f"{REPO_URL}/blob/main/"), href


@pytest.mark.xfail(strict=True)
def test_the_docs_contents_start_with_lexical_elements_as_on_the_boards(client):
    html = client.get("/docs").text
    contents = html.split('class="contents"', 1)[1].split("</nav>", 1)[0]

    first = re.search(r'href="#([^"]+)"[^>]*>([^<]+)<', contents)
    assert first is not None
    assert (first.group(1), first.group(2).strip()) == ("lexical-elements", "Lexical elements")

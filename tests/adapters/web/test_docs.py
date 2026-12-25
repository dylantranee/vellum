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


def test_relative_links_go_to_the_repository():
    markdown = "See [the grammar](../vellum/adapters/antlr/Vellum.g4).\n"

    html = render_docs(markdown, REPO).html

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
            assert href.startswith(f"{REPO_URL}/blob/main/"), href


def test_the_docs_contents_start_with_the_first_diagram(client):
    html = client.get("/docs").text
    contents = html.split('class="contents"', 1)[1].split("</nav>", 1)[0]

    first = re.search(r'href="#([^"]+)"[^>]*>([^<]+)<', contents)
    assert first is not None
    assert (first.group(1), first.group(2).strip()) == ("first-diagram", "First diagram")


def test_the_first_example_is_followed_by_its_drawing(client):
    html = client.get("/docs").text
    first = re.search(r"^```\n(.*?)^```", LANGUAGE_MD, re.S | re.M).group(1)
    drawing = client.post("/compile", json={"source": first}).json()["drawings"][-1]

    assert html.count('class="docs-drawing"') == 1
    example, rest = html.split("</pre>", 1)
    assert "First diagram" in example
    label = 'tabindex="0" role="img" aria-label="The drawing of this example"'
    assert rest.lstrip().startswith(f'<div class="docs-drawing" {label}>{drawing["svg"]}</div>')

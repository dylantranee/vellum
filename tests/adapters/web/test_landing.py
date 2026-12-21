"""GET /: the landing page (landing track).

Expected copy comes from docs/design.md ("Landing page") and the LandingPage
board; expected drawings and errors are the compiler's own output for the
example files, checked through the ``vellum-*`` classes of docs/svg-contract.md.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[3]
DESIGN = (ROOT / "docs" / "design.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
HERO = (ROOT / "examples" / "hero.c4").read_text(encoding="utf-8")

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag: str, attrs: dict[str, str | None], parent: Node | None):
        self.tag, self.attrs, self.parent = tag, attrs, parent
        self.children: list[Node | str] = []

    @property
    def classes(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    def text(self, *, spoken: bool = False) -> str:
        """All text inside; ``spoken`` skips aria-hidden subtrees, as a screen reader does."""
        parts = []
        for child in self.children:
            if isinstance(child, str):
                parts.append(child)
            elif not (spoken and child.attrs.get("aria-hidden") == "true"):
                parts.append(child.text(spoken=spoken))
        return "".join(parts)

    def words(self, **kw) -> str:
        return " ".join(self.text(**kw).split())

    def iter(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.iter()

    def find_all(self, tag: str | None = None, cls: str | None = None, **attrs: str) -> list[Node]:
        return [
            n
            for n in self.iter()
            if (tag is None or n.tag == tag)
            and (cls is None or cls in n.classes)
            and all(n.attrs.get(k.replace("_", "-")) == v for k, v in attrs.items())
        ]

    def find(self, tag: str | None = None, cls: str | None = None, **attrs: str) -> Node:
        found = self.find_all(tag, cls, **attrs)
        assert found, f"no <{tag}> with class={cls} {attrs}"
        return found[0]


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.node = Node("#document", {}, None)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.node)
        self.node.children.append(node)
        if tag not in VOID:
            self.node = node

    def handle_startendtag(self, tag, attrs):
        self.node.children.append(Node(tag, dict(attrs), self.node))

    def handle_endtag(self, tag):
        node = self.node
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.node = node.parent

    def handle_data(self, data):
        self.node.children.append(data)


def parse(html: str) -> Node:
    builder = _Builder()
    builder.feed(html)
    return builder.root


@pytest.fixture(scope="module")
def page(client) -> Node:
    response = client.get("/")
    assert response.status_code == 200
    return parse(response.text)


def _design_table() -> list[list[str]]:
    """The comparison table under "How Vellum differs" in docs/design.md."""
    section = DESIGN.split("How Vellum differs", 1)[1]
    rows = [line.strip() for line in section.splitlines() if line.strip().startswith("|")]
    table = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        if all(set(cell) <= {"-"} for cell in cells):
            continue
        table.append(cells)
        if len(table) == 5:
            break
    return table


# -- Hero ---------------------------------------------------------------------


def test_the_headline_reads_as_one_sentence_with_architecture(page):
    h1 = page.find("h1")

    assert h1.words(spoken=True) == "Describe your architecture. Vellum draws the diagram."


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_headline_word_cycles_through_three_words(page):
    pill = page.find("h1").find(cls="word-pill")

    assert [w.words() for w in pill.find_all("span", cls="word")] == ["architecture", "containers", "systems"]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_subhead_is_the_design_copy(page):
    hero = page.find("section", id="hero")

    assert hero.find("p", cls="subhead").words() == (
        "Say what each element is and where it sits. Vellum sizes the boxes, draws the system "
        "boundary and routes the arrows into a C4 container diagram."
    )


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_hero_buttons_open_the_playground_and_the_docs(page):
    hero = page.find("section", id="hero")
    links = [(a.words(), a.attrs.get("href")) for a in hero.find_all("a", cls="button")]

    assert links == [("Open the playground", "/playground"), ("Read the docs", "/docs")]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_hero_editor_shows_the_hero_file_line_by_line(page):
    source = page.find(id="hero-source")
    lines = [line.text() for line in source.find_all("span", cls="line")]

    assert lines == HERO.rstrip("\n").split("\n")
    assert page.find(id="hero").find(cls="edit-me").words() == "Edit me"


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_hero_drawing_is_the_compilers_drawing_of_the_hero_file(page):
    drawing = page.find(id="hero-drawing").find("svg", cls="vellum-diagram")

    nodes = {g.attrs["data-id"] for g in drawing.find_all("g", cls="vellum-node")}
    edges = {(p.attrs["data-from"], p.attrs["data-to"]) for p in drawing.find_all("path", cls="vellum-edge")}
    assert nodes == {"reader", "tui", "backend", "db"}
    assert edges == {("reader", "tui"), ("tui", "backend"), ("backend", "db")}
    assert [g.attrs["data-id"] for g in drawing.find_all("g", cls="vellum-boundary")] == ["mangahub"]


# -- Sections -----------------------------------------------------------------


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_sections_come_in_the_design_order(page):
    headings = [h.words() for h in page.find("main").find_all("h2")]

    assert headings == [
        "How it works",
        "What the playground does for you",
        "Examples",
        "How Vellum differs",
        "Mistakes in plain words",
        "Run it on your machine",
        "Your next diagram is a few lines away.",
    ]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_how_it_works_has_three_steps(page):
    steps = page.find("section", id="how").find_all("h3")

    assert [h.words() for h in steps] == ["Write a .c4 file", "See the drawing", "Export it"]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_timeline_shows_four_playground_features(page):
    steps = page.find("section", id="features").find_all("h3")

    assert [h.words() for h in steps] == [
        "Redraws as you type",
        "Mistakes answer back",
        "Zoom, pan and fit",
        "Export SVG or PNG",
    ]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_each_example_is_a_real_drawing_with_its_title_and_no_counts(page):
    cards = page.find("section", id="examples").find_all(cls="example")

    assert [card.find(cls="example-title").words() for card in cards] == ["MangaHub", "Shop", "Blog"]
    for card in cards:
        svg = card.find("svg", cls="vellum-diagram")
        assert svg.find_all("g", cls="vellum-node")
        assert not re.search(r"\d+ (people|person|containers?|relationships?)", card.words())


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_comparison_table_is_the_design_table_verbatim(page):
    # The page turns the design table sideways, as the board does: the four
    # tools across, "Layout" and "What it draws" down.
    table = page.find("section", id="differs").find("table")
    header = [th.words() for th in table.find("thead").find_all("th")]
    body = [[td.words() for td in tr.find_all("td")] for tr in table.find("tbody").find_all("tr")]
    [design_header, *design_rows] = _design_table()

    assert header == ["", "Vellum", "Structurizr DSL", "C4-PlantUML", "Mermaid C4"]
    assert header[1:] == [row[0] for row in design_rows]
    assert body == [
        [name, *(row[column] for row in design_rows)]
        for column, name in enumerate(design_header[1:], start=1)
    ]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_mistake_is_the_compilers_own_message(page):
    error = page.find("section", id="mistakes").find("pre").text()

    assert error.split("\n") == [
        "mistake.c4:2:28: error: unknown element 'redaer'",
        'person admin "Admin" below redaer',
        "                           ^^^^^^",
        "  did you mean 'reader'?",
    ]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_run_commands_appear_verbatim_in_the_readme(page):
    blocks = [pre.text().strip("\n").split("\n") for pre in page.find("section", id="run").find_all("pre")]
    readme_lines = {line.strip() for line in README.splitlines()}

    assert [block[0] for block in blocks] == ["python -m venv .venv", "docker build -t vellum ."]
    for block in blocks:
        for command in block:
            assert command in readme_lines


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_closing_panel_offers_the_playground_and_the_docs(page):
    closing = page.find("section", id="start")
    links = [(a.words(), a.attrs.get("href")) for a in closing.find_all("a", cls="button")]

    assert links == [("Open the playground", "/playground"), ("Read the docs", "/docs")]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_footer_has_version_licence_docs_and_source(page):
    footer = page.find("footer")
    links = [(a.words(), a.attrs.get("href")) for a in footer.find_all("a")]

    assert footer.find(cls="licence").words() == "Vellum 0.1.0 - MIT License"
    assert links == [("Docs", "/docs"), ("github.com/DylanTran0/vellum", "https://github.com/DylanTran0/vellum")]


@pytest.mark.xfail(strict=True, reason="red: landing page not built")
def test_the_header_is_the_site_nav_with_a_playground_button(page):
    nav = page.find("nav", aria_label="Site")
    hrefs = [a.attrs.get("href") for a in nav.find_all("a")]

    assert hrefs == ["/", "/docs", "https://github.com/DylanTran0/vellum", "/playground"]
    assert nav.find("a", aria_label="Vellum on GitHub")
    button = nav.find("a", href="/playground")
    assert [s.words() for s in button.find_all("span")] == ["Open the playground", "Playground"]

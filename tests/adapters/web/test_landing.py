"""GET /: the landing page.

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



def test_the_headline_reads_as_one_sentence_with_architecture(page):
    h1 = page.find("h1")

    assert h1.words(spoken=True) == "Describe your architecture. Vellum draws the diagram."


def test_the_headline_word_cycles_through_three_words(page):
    pill = page.find("h1").find(cls="word-pill")

    assert [w.words() for w in pill.find_all("span", cls="word")] == ["architecture", "containers", "systems"]


def test_the_subhead_is_the_design_copy(page):
    hero = page.find("section", id="hero")

    assert hero.find("p", cls="subhead").words() == (
        "Say what each element is and where it sits. Vellum sizes the boxes and routes the arrows "
        "into C4 context, container and component diagrams."
    )


def test_the_hero_buttons_open_the_playground_and_the_docs(page):
    hero = page.find("section", id="hero")
    links = [(a.words(), a.attrs.get("href")) for a in hero.find_all("a", cls="button")]

    assert links == [("Open the playground", "/playground"), ("Read the docs", "/docs")]


def test_the_hero_editor_shows_the_hero_file_line_by_line(page):
    rows = page.find(id="hero-source").find_all("span", cls="line")

    assert [row.find(cls="text").text() for row in rows] == HERO.split("\n")


def test_the_hero_editor_numbers_its_lines_like_the_editor(page):
    rows = page.find(id="hero-source").find_all("span", cls="line")

    assert [row.find(cls="ln").text() for row in rows] == [str(n) for n in range(1, len(rows) + 1)]
    assert all(row.find(cls="ln").attrs.get("aria-hidden") == "true" for row in rows)
    assert all(row.find(cls="fold") is not None for row in rows)


def test_static_code_knows_the_block_braces_for_its_guides_and_chevrons(page):
    for sheet in page.find_all(cls="code-sheet"):
        assert (sheet.attrs.get("data-open"), sheet.attrs.get("data-close")) == ("{", "}")


def test_the_hero_editor_has_no_edit_me_label(page):
    assert "Edit me" not in page.find(id="hero").text()


def test_a_text_cursor_waits_at_the_end_of_the_hero_source(page):
    texts = [row.find(cls="text") for row in page.find(id="hero-source").find_all("span", cls="line")]
    last_line = [text for text in texts if text.text()][-1]
    cursor = last_line.children[-1]

    assert isinstance(cursor, Node) and "hero-cursor" in cursor.classes
    assert cursor.attrs.get("aria-hidden") == "true"
    assert cursor.text() == ""


def test_the_hero_drawing_is_the_compilers_drawing_of_the_hero_file(page):
    drawing = page.find(id="hero-drawing").find("svg", cls="vellum-diagram")

    nodes = {g.attrs["data-id"] for g in drawing.find_all("g", cls="vellum-node")}
    edges = {(p.attrs["data-from"], p.attrs["data-to"]) for p in drawing.find_all("path", cls="vellum-edge")}
    assert nodes == {"reader", "tui", "backend", "db"}
    assert edges == {("reader", "tui"), ("tui", "backend"), ("backend", "db")}
    assert [g.attrs["data-id"] for g in drawing.find_all("g", cls="vellum-boundary")] == ["mangahub"]



def test_the_sections_come_in_the_design_order(page):
    headings = [h.words() for h in page.find("main").find_all("h2")]

    assert headings == [
        "How it works",
        "What the playground does for you",
        "One model, every level",
        "A diagram for every question",
        "How Vellum differs",
        "Mistakes in plain words",
        "Run it on your machine",
        "Your next diagram is a few lines away.",
    ]


def test_how_it_works_has_three_steps(page):
    steps = page.find("section", id="how").find_all("h3")

    assert [h.words() for h in steps] == ["Write a .c4 file", "See the drawing", "Export it"]


def test_the_timeline_shows_four_playground_features(page):
    steps = page.find("section", id="features").find_all("h3")

    assert [h.words() for h in steps] == [
        "Redraws as you type",
        "Mistakes answer back",
        "Zoom, pan and fit",
        "Download SVG or PNG",
    ]


def test_no_clip_or_hero_shows_the_old_export_pill(page):
    shown = [page.find("section", id="hero"), *page.find("section", id="features").find_all(cls="clip")]

    for part in shown:
        assert "Export" not in part.words()


def _menu_labels(items: list[Node]) -> list[str]:
    return [(item.find(cls="copy-idle") if item.find_all(cls="copy-idle") else item).words() for item in items]


def test_the_download_clip_opens_the_playgrounds_download_menu(page, client):
    playground = parse(client.get("/playground").text)
    feature = next(
        f for f in page.find("section", id="features").find_all(cls="feature")
        if f.find("h3").words() == "Download SVG or PNG"
    )
    clip = feature.find(cls="clip")

    assert [b.words() for b in clip.find(cls="clip-toolbar").find_all(cls="clip-tool")] == [
        "Open", "Download", "Examples",
    ]
    assert _menu_labels(clip.find(cls="clip-menu").find_all(cls="clip-item")) == _menu_labels(
        playground.find(id="download-menu").find_all(role="menuitem")
    )


def test_every_level_says_what_a_view_statement_does(page):
    section = page.find("section", id="levels")

    assert section.find("p", cls="lead").words() == (
        "Declare each element once. Each view statement draws it at one level: "
        "context, containers or components."
    )


def test_every_level_draws_the_views_of_the_code_beside_it(page, client):
    section = page.find("section", id="levels")
    source = section.find("pre").text()
    compiled = client.post("/compile", json={"source": source}).json()

    assert compiled["warnings"] == []
    assert [(d["key"], d["label"]) for d in compiled["drawings"]] == [
        ("context-mangahub", "Context"), ("containers-mangahub", "Containers"), ("components-backend", "Backend"),
    ]
    panels = section.find_all(role="tabpanel")
    assert len(panels) == len(compiled["drawings"])
    for panel, drawing in zip(panels, compiled["drawings"], strict=True):
        shown = {g.attrs["data-id"] for g in panel.find_all("g") if "data-id" in g.attrs}
        assert shown == {g.attrs["data-id"] for g in parse(drawing["svg"]).find_all("g") if "data-id" in g.attrs}


def test_every_level_shows_the_mangahub_example_whole(page):
    code = page.find("section", id="levels").find("pre")

    assert code.text().strip() == (ROOT / "examples" / "mangahub.c4").read_text(encoding="utf-8").strip()
    assert code.attrs["tabindex"] == "0"


def test_every_level_shows_an_external_system_a_database_and_the_components(page):
    context, containers, components = page.find("section", id="levels").find_all(role="tabpanel")

    assert "[Software System, External]" in context.text()
    assert "backend.db" in containers.text()
    shapes = [g.attrs["data-shape"] for g in components.find_all("g") if "data-shape" in g.attrs]
    assert shapes.count("component") == 6


def test_every_level_has_a_tab_per_drawing_and_starts_on_the_containers(page):
    section = page.find("section", id="levels")
    tabs = section.find(role="tablist").find_all(role="tab")
    panels = section.find_all(role="tabpanel")

    assert [tab.words() for tab in tabs] == ["Context", "Containers", "Components"]
    assert [tab.attrs["aria-selected"] for tab in tabs] == ["false", "true", "false"]
    assert [tab.attrs["aria-controls"] for tab in tabs] == [panel.attrs["id"] for panel in panels]
    assert [panel.attrs["aria-labelledby"] for panel in panels] == [tab.attrs["id"] for tab in tabs]
    assert ["hidden" in panel.attrs for panel in panels] == [True, False, True]


def test_every_level_shows_no_tabs_until_the_script_can_switch_them(page):
    assert "hidden" in page.find("section", id="levels").find(role="tablist").attrs


def test_the_page_uses_no_id_twice(page):
    ids = [n.attrs["id"] for n in page.iter() if "id" in n.attrs]

    assert len(ids) == len(set(ids))


def test_the_comparison_lead_says_what_sets_vellum_apart(page):
    assert page.find("section", id="differs").find("p", cls="lead").words() == (
        "Other diagram-as-code tools draw C4 too. Vellum places each element where you say."
    )


def test_the_cards_show_every_kind_of_diagram_and_say_what_it_is_for(page):
    section = page.find("section", id="examples")
    cards = section.find_all(cls="example")

    assert section.find("h2").words() == "A diagram for every question"
    assert [(c.find(cls="example-title").words(), c.find(cls="example-text").words()) for c in cards] == [
        ("System Landscape Diagram", "Every person and system, and how they connect."),
        ("System Context Diagram", "One system, the people who use it and the systems it talks to."),
        ("Container Diagram", "The apps, services and databases inside one system."),
        ("Component Diagram", "The parts inside one container."),
    ]
    for card in cards:
        svg = card.find("svg", cls="vellum-diagram")
        assert svg.find_all("g", cls="vellum-node")
        assert not re.search(r"\d+ (people|person|containers?|relationships?)", card.words())


def test_an_example_opens_in_the_playground_on_the_drawing_its_card_shows(page, client):
    cards = page.find("section", id="examples").find_all(cls="example")

    assert [(card.attrs["data-carry"], card.attrs["data-view"]) for card in cards] == [
        ("shop", "landscape"),
        ("newsletter", "context-news"),
        ("shop", "containers-shop"),
        ("mangahub", "components-backend"),
    ]
    for card in cards:
        source = client.get("/example", params={"name": card.attrs["data-carry"]}).json()["source"]
        assert page.find("template", id=f"source-{card.attrs['data-carry']}").text() == source
        compiled = client.post("/compile", json={"source": source}).json()
        assert compiled["warnings"] == []
        [svg] = [d["svg"] for d in compiled["drawings"] if d["key"] == card.attrs["data-view"]]
        shown = {g.attrs["data-id"] for g in card.find_all("g") if "data-id" in g.attrs}
        assert shown == {g.attrs["data-id"] for g in parse(svg).find_all("g") if "data-id" in g.attrs}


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


def _frame(node: Node, hide: str) -> str:
    """The text of a looping clip in one frame: the swapped-out spans (class ``hide``)
    and the line numbers left out."""
    parts = []
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        elif not ({hide, "ln"} & child.classes):
            parts.append(_frame(child, hide))
    return "".join(parts)


def _mistake_clip(page) -> Node:
    feature = next(
        f for f in page.find("section", id="features").find_all(cls="feature")
        if f.find("h3").words() == "Mistakes answer back"
    )
    return feature.find(cls="clip")


def test_the_mistake_clip_types_a_typo_and_fixes_it(page):
    source = _mistake_clip(page).find("pre")
    rows = source.find_all(cls="line")

    assert [_frame(row, hide="good") for row in rows] == [
        'person reader "Reader"',
        'person admin "Admin"',
        "  below redaer",
    ]
    assert [_frame(row, hide="typo") for row in rows] == [
        'person reader "Reader"',
        'person admin "Admin"',
        "  below reader",
    ]
    assert [s.text() for s in source.find_all(cls="squiggle")] == ["redaer"]
    assert [s.text() for s in source.find_all(cls="ln")][:2] == ["1", "2"]


def test_the_mistake_clips_dimmed_drawing_is_the_compilers_drawing_of_its_source(page):
    drawing = _mistake_clip(page).find(cls="clip-drawing").find("svg", cls="vellum-diagram")

    nodes = {g.attrs["data-id"]: g.words() for g in drawing.find_all("g", cls="vellum-node")}
    assert set(nodes) == {"reader", "admin"}
    assert "Reader" in nodes["reader"] and "Admin" in nodes["admin"]
    y = {id: float(drawing.find("g", data_id=id).attrs["data-y"]) for id in nodes}
    assert y["admin"] > y["reader"]
    assert drawing.find_all("path", cls="vellum-edge") == []


def test_the_mistake_clip_lists_the_problem_as_the_playground_does(page):
    problems = _mistake_clip(page).find(cls="clip-problems")

    assert problems.find(cls="clip-problems-head").words() == "1 problem"
    row = problems.find(cls="clip-problem")
    assert row.find(cls="clip-problem-pos").words() == "3:9"
    assert row.find(cls="clip-problem-message").words() == "unknown element 'redaer'"
    assert row.find(cls="clip-problem-hint").words() == "did you mean 'reader' (line 1)?"


def test_the_mistake_clips_problem_is_the_compilers_own(client):
    source = 'person reader "Reader"\nperson admin "Admin"\n  below redaer\n'
    [error] = client.post("/compile", json={"source": source}).json()["errors"]

    assert (error["line"], error["col"], error["message"]) == (3, 9, "unknown element 'redaer'")
    assert (error["suggestion"], error["suggestion_line"]) == ("reader", 1)


# The file is bad.c4, as on the boards and in the README; a longer name made the first
# line scroll sideways at 390 px. As on the board, the misspelt name is
# underlined in the source line instead of a caret line under it.
def test_the_mistake_is_the_compilers_own_message_with_the_name_underlined(page):
    example = ROOT / "examples" / "bad.c4"
    source_line = example.read_text(encoding="utf-8").splitlines()[1]
    error = page.find("section", id="mistakes").find("pre")

    assert error.text().split("\n") == [
        f"{example.name}:2:28: error: unknown element 'redaer'",
        source_line,
        "  did you mean 'reader' (line 1)?",
    ]
    assert [span.text() for span in error.find_all("span", cls="squiggle")] == ["redaer"]
    assert "^" not in error.text()


def test_the_run_commands_appear_verbatim_in_the_readme(page):
    blocks = [pre.text().strip("\n").split("\n") for pre in page.find("section", id="run").find_all("pre")]
    readme_lines = {line.strip() for line in README.splitlines()}

    assert [block[0] for block in blocks] == ["python -m venv .venv", "docker build -t vellum ."]
    for block in blocks:
        for command in block:
            assert command in readme_lines


def test_the_closing_panel_offers_the_playground_and_the_docs(page):
    closing = page.find("section", id="start")
    links = [(a.words(), a.attrs.get("href")) for a in closing.find_all("a", cls="button")]

    assert links == [("Open the playground", "/playground"), ("Read the docs", "/docs")]


def test_the_footer_has_version_licence_docs_and_source(page):
    footer = page.find("footer")
    links = [(a.words(), a.attrs.get("href")) for a in footer.find_all("a")]

    assert footer.find(cls="licence").words() == "Vellum 0.1.0 - MIT License"
    assert links == [("Docs", "/docs"), ("github.com/dylantranee/vellum", "https://github.com/dylantranee/vellum")]


def test_the_header_is_the_site_nav_with_a_playground_button(page):
    nav = page.find("nav", aria_label="Site")
    hrefs = [a.attrs.get("href") for a in nav.find_all("a")]

    assert hrefs == ["/", "/docs", "https://github.com/dylantranee/vellum", "/playground"]
    assert nav.find("a", aria_label="Vellum on GitHub")
    button = nav.find("a", href="/playground")
    assert [s.words() for s in button.find_all("span")] == ["Open the playground", "Playground"]

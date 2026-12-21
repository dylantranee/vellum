"""GET /playground: the playground page (playground track).

The markup the page's scripts and the browser checks rely on, against
docs/design.md ("Playground") and the frozen ids of the redesign plan. Layout,
colour and behaviour are checked in the browser, not here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser

import pytest

from vellum.bootstrap import REPO_URL

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


@dataclass
class Element:
    tag: str
    attrs: dict[str, str | None]
    children: list[Element | str] = field(default_factory=list)

    @property
    def text(self) -> str:
        """The text a reader sees, whitespace collapsed."""
        parts = [c if isinstance(c, str) else c.text for c in self.children]
        return " ".join(" ".join(parts).split())

    def iter(self):
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.iter()

    def find_all(self, predicate) -> list[Element]:
        return [e for e in self.iter() if predicate(e)]

    def by_id(self, element_id: str) -> Element:
        [found] = self.find_all(lambda e: e.attrs.get("id") == element_id)
        return found

    def has_class(self, name: str) -> bool:
        return name in (self.attrs.get("class") or "").split()


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.root = Element("#document", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        element = Element(tag, dict(attrs))
        self.stack[-1].children.append(element)
        if tag not in VOID:
            self.stack.append(element)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse(html: str) -> Element:
    builder = _TreeBuilder()
    builder.feed(html)
    return builder.root


@pytest.fixture(scope="module")
def page(client) -> Element:
    return parse(client.get("/playground").text)


@pytest.fixture(scope="module")
def body(page) -> Element:
    [found] = page.find_all(lambda e: e.tag == "body")
    return found


def _button_named(root: Element, name: str) -> Element:
    """The one button or link whose accessible name is `name` (aria-label, else text)."""
    found = root.find_all(
        lambda e: e.tag in {"button", "a"} and (e.attrs.get("aria-label") or e.text) == name
    )
    assert len(found) == 1, f"{len(found)} controls named {name!r}"
    return found[0]


# Slice 1: the restyle.

KEPT_IDS = [
    "editor", "problems", "status", "sheet", "open", "save", "reset", "syntax",
    "zoom-out", "zoom-in", "zoom-actual", "zoom-fit",
]
NEW_IDS = ["export", "export-menu", "share", "copy-png", "copy-svg", "more", "view-toggle"]


@pytest.mark.parametrize("element_id", KEPT_IDS)
def test_the_ids_kept_from_the_old_playground_are_on_the_page(page, element_id):
    assert page.by_id(element_id)


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
@pytest.mark.parametrize("element_id", NEW_IDS)
def test_the_new_frozen_ids_are_on_the_page(page, element_id):
    assert page.by_id(element_id)


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_the_top_pill_holds_the_wordmark_file_actions_and_the_syntax_button(page):
    [pill] = page.find_all(lambda e: e.has_class("top-pill"))

    wordmark = _button_named(pill, "Vellum home")
    assert wordmark.attrs["href"] == "/"
    assert [pill.by_id(i).text for i in ("open", "save", "reset")] == ["Open", "Save", "Reset to example"]
    syntax = pill.by_id("syntax")
    assert syntax.attrs["aria-label"] == "Syntax reference"
    assert syntax.attrs["aria-expanded"] == "false"


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_the_more_menu_lists_the_file_actions_docs_and_github(page):
    more = page.by_id("more")
    assert more.attrs["aria-label"] == "More"
    assert more.attrs["aria-expanded"] == "false"
    menu = page.by_id(more.attrs["aria-controls"])

    items = menu.find_all(lambda e: e.attrs.get("role") == "menuitem")
    assert [i.text for i in items] == ["Open…", "Save", "Reset to example", "Docs", "Vellum on GitHub"]
    assert items[3].attrs["href"] == "/docs"
    assert items[4].attrs["href"] == REPO_URL


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_the_title_block_and_its_counts_are_gone(client):
    html = client.get("/playground").text

    assert "title-block" not in html
    assert "data-count" not in html


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_the_drawing_viewport_takes_focus(page):
    sheet = page.by_id("sheet")
    [viewport] = sheet.find_all(lambda e: e.has_class("sheet-viewport"))

    assert viewport.attrs["tabindex"] == "0"
    assert viewport.attrs["aria-label"] == "Drawing"


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_zoom_has_out_level_in_and_fit(page):
    assert page.by_id("zoom-out").attrs["aria-label"] == "Zoom out"
    assert page.by_id("zoom-actual").attrs["aria-label"] == "Zoom to 100%"
    assert page.by_id("zoom-in").attrs["aria-label"] == "Zoom in"
    assert page.by_id("zoom-fit").attrs["aria-label"] == "Fit to screen"


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_export_opens_a_menu_with_the_two_downloads(page):
    export = page.by_id("export")
    assert export.text == "Export"
    assert export.attrs["aria-haspopup"] == "menu"
    assert export.attrs["aria-controls"] == "export-menu"

    menu = page.by_id("export-menu")
    assert menu.attrs["role"] == "menu"
    assert page.by_id("download-svg").text == "Download SVG"
    assert page.by_id("download-png").text == "Download PNG"


@pytest.mark.xfail(strict=True, reason="red: playground restyle not built yet")
def test_phones_switch_between_code_and_drawing(page, body):
    toggle = page.by_id("view-toggle")
    buttons = toggle.find_all(lambda e: e.tag == "button")

    assert [b.text for b in buttons] == ["Code", "Drawing"]
    assert [b.attrs["aria-pressed"] for b in buttons] == ["true", "false"]
    assert body.attrs["data-layout"] == "code"

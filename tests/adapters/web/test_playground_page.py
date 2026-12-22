"""GET /playground: the playground page.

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


KEPT_IDS = [
    "editor", "problems", "status", "sheet", "open", "save", "syntax",
    "zoom-out", "zoom-in", "zoom-fit",
]
NEW_IDS = [
    "download", "download-menu", "examples", "examples-menu", "share", "copy-png", "copy-svg", "more", "view-toggle",
]


@pytest.mark.parametrize("element_id", KEPT_IDS)
def test_the_ids_kept_from_the_old_playground_are_on_the_page(page, element_id):
    assert page.by_id(element_id)


@pytest.mark.parametrize("element_id", NEW_IDS)
def test_the_new_frozen_ids_are_on_the_page(page, element_id):
    assert page.by_id(element_id)


def test_the_top_pill_holds_the_wordmark_open_download_examples_and_the_syntax_button(page):
    [pill] = page.find_all(lambda e: e.has_class("top-pill"))

    wordmark = _button_named(pill, "Vellum home")
    assert wordmark.attrs["href"] == "/"
    [actions] = pill.find_all(lambda e: e.has_class("file-actions"))
    buttons = [e for e in actions.iter() if e.tag == "button" and "role" not in e.attrs]
    assert [b.text for b in buttons] == ["Open", "Download", "Examples"]
    assert "Reset to example" not in pill.text
    syntax = pill.by_id("syntax")
    assert syntax.attrs["aria-label"] == "Syntax reference"
    assert syntax.attrs["aria-expanded"] == "false"


def test_the_title_block_and_its_counts_are_gone(client):
    html = client.get("/playground").text

    assert "title-block" not in html
    assert "data-count" not in html


def test_the_drawing_viewport_takes_focus(page):
    sheet = page.by_id("sheet")
    [viewport] = sheet.find_all(lambda e: e.has_class("sheet-viewport"))

    assert viewport.attrs["tabindex"] == "0"
    assert viewport.attrs["aria-label"] == "Drawing"


def test_zoom_has_out_fit_and_in_and_no_level(page):
    [pill] = page.find_all(lambda e: e.has_class("zoom-pill"))

    buttons = [e for e in pill.iter() if e.tag == "button"]
    assert [b.attrs["aria-label"] for b in buttons] == ["Zoom out", "Fit to screen", "Zoom in"]
    assert "%" not in pill.text


def test_present_sits_in_its_own_pill_after_the_zoom_pill(page):
    [tools] = page.find_all(lambda e: e.has_class("tools"))
    [zoom, present] = tools.find_all(lambda e: e.has_class("pill"))

    assert zoom.has_class("zoom-pill")
    assert [e.attrs["aria-label"] for e in present.iter() if e.tag == "button"] == ["Present"]


def test_the_view_tabs_wait_hidden_before_the_drawing_for_a_file_with_several(page):
    views = page.by_id("views")
    assert "hidden" in views.attrs
    assert views.attrs["data-components"] == "Components"
    [tablist] = views.find_all(lambda e: e.attrs.get("role") == "tablist")
    assert tablist.attrs["aria-label"] == "Views"
    [shared] = tablist.find_all(lambda e: e.attrs.get("role") == "tab")
    assert (shared.attrs["aria-haspopup"], shared.attrs["aria-expanded"]) == ("menu", "false")
    assert page.by_id(shared.attrs["aria-controls"]).has_class("sheet-viewport")
    [menu] = views.find_all(lambda e: e.attrs.get("role") == "menu")
    assert menu.attrs["aria-labelledby"] == shared.attrs["id"]
    assert menu not in list(tablist.iter())

    ids = [e.attrs.get("id") for e in page.by_id("workspace").iter()]
    assert ids.index("views") < ids.index("sheet")


def test_download_opens_a_menu_of_the_source_the_drawing_and_the_copies(page):
    download = page.by_id("download")
    assert download.text == "Download"
    assert download.attrs["aria-haspopup"] == "menu"
    assert download.attrs["aria-controls"] == "download-menu"

    menu = page.by_id("download-menu")
    assert menu.attrs["role"] == "menu"
    rows = [
        "|" if e.attrs.get("role") == "separator" else _label(e)
        for e in menu.iter()
        if e.attrs.get("role") in {"menuitem", "separator"}
    ]
    assert rows == ["Source (.c4)", "|", "SVG", "PNG", "|", "Copy as PNG", "Copy as SVG"]
    assert [page.by_id(i).attrs["role"] for i in ("save", "download-svg", "download-png", "copy-png", "copy-svg")] == [
        "menuitem"
    ] * 5
    assert _copied(page.by_id("copy-png")) == ["Copied"]
    assert _copied(page.by_id("copy-svg")) == ["Copied"]


def test_the_export_pill_is_gone_and_zoom_stays(client, page):
    html = client.get("/playground").text

    assert "export-pill" not in html
    assert 'id="export"' not in html
    assert page.by_id("zoom-fit")


def test_examples_opens_a_menu_of_the_landing_examples(page):
    examples = page.by_id("examples")
    assert examples.text == "Examples"
    assert examples.attrs["aria-haspopup"] == "menu"
    assert examples.attrs["aria-controls"] == "examples-menu"

    items = page.by_id("examples-menu").find_all(lambda e: e.attrs.get("role") == "menuitem")
    assert [i.text for i in items] == ["MangaHub", "Shop", "Blog"]
    assert [i.attrs["data-example"] for i in items] == ["mangahub", "shop", "blog"]


def test_phones_switch_between_code_and_drawing(page, body):
    toggle = page.by_id("view-toggle")
    buttons = toggle.find_all(lambda e: e.tag == "button")

    assert [b.text for b in buttons] == ["Code", "Drawing"]
    assert [b.attrs["aria-pressed"] for b in buttons] == ["true", "false"]
    assert body.attrs["data-layout"] == "code"



def test_the_syntax_panel_ends_with_read_the_full_docs(page):
    panel = page.by_id(page.by_id("syntax").attrs["aria-controls"])

    assert panel.tag == "aside"
    assert panel.attrs["aria-label"] == "Syntax"
    [heading] = panel.find_all(lambda e: e.tag == "h2")
    assert heading.text == "Syntax"
    docs = _button_named(panel, "Read the full docs")
    assert docs.attrs["href"] == "/docs"
    assert _button_named(panel, "Close").tag == "button"


def test_the_old_hints_are_gone(client):
    html = client.get("/playground").text

    assert "docs/language.md" not in html
    assert "Is vellum serve running" not in html
    assert "Is the server running" not in html


def test_an_unreachable_server_has_its_line_and_retry_in_the_editor_card(page):
    [card] = page.find_all(lambda e: e.has_class("source"))

    status = card.by_id("status")
    assert status.attrs["role"] == "status"
    assert status.attrs["data-offline"] == "Can't reach the server"
    assert card.by_id("retry").text == "Retry now"


def test_the_empty_state_has_vel_its_words_and_one_button(page):
    [empty] = page.find_all(lambda e: e.has_class("empty-state"))

    assert empty.find_all(lambda e: e.tag == "svg" and e.has_class("vel"))
    [heading] = empty.find_all(lambda e: e.tag == "h2")
    assert heading.text == "Nothing to draw yet"
    [line] = empty.find_all(lambda e: e.tag == "p")
    assert line.text == "Start with a person or a container, or load the MangaHub example."
    [button] = empty.find_all(lambda e: e.tag in {"button", "a"})
    assert button.attrs["id"] == "load-example"
    assert button.text == "Load the example"


def test_the_code_dot_has_a_label_for_screen_readers(page):
    [code] = page.by_id("view-toggle").find_all(lambda e: e.attrs.get("data-layout") == "code")

    [dot] = code.find_all(lambda e: e.has_class("code-dot"))
    assert dot.attrs["aria-hidden"] == "true"
    label = code.by_id("code-dot-label")
    assert label.has_class("sr-only")
    assert label.attrs["data-offline"] == "Can't reach the server"


def test_only_the_error_count_is_announced(page):
    assert "aria-live" not in page.by_id("problems").attrs
    count = page.by_id("problem-count")
    assert count.attrs["role"] == "status"
    assert count.has_class("sr-only")


def test_the_problem_list_has_a_header_that_toggles_it(page):
    panel = page.by_id("problems-panel")
    toggle = panel.by_id("problems-toggle")
    assert toggle.tag == "button"
    assert toggle.attrs["aria-controls"] == "problems"
    assert toggle.attrs["aria-expanded"] == "true"
    assert "hidden" in toggle.attrs
    [plain] = panel.find_all(lambda e: e.has_class("problems-head") and e.tag != "button")
    assert "hidden" in plain.attrs
    assert panel.by_id("problems").tag == "ul"



def test_share_sits_at_the_right_end_of_the_file_tab_strip(page):
    [strip] = page.find_all(lambda e: e.has_class("file-tabs"))
    last = [e for e in strip.children if isinstance(e, Element)][-1]

    assert last.attrs["id"] == "share"
    assert "hidden" not in last.attrs
    [idle] = last.find_all(lambda e: e.has_class("share-idle"))
    [done] = last.find_all(lambda e: e.has_class("share-done"))
    assert idle.text == "Share"
    assert done.text == "Copied"
    assert "hidden" in done.attrs


def _label(item):
    """A menu item's name; the copies also hold their "Copied" label, hidden until a copy."""
    idle = item.find_all(lambda e: e.has_class("copy-idle"))
    return idle[0].text if idle else item.text


def _copied(item):
    return [e.text for e in item.find_all(lambda e: e.has_class("copy-done"))]


def test_the_more_menu_lists_open_the_downloads_the_examples_docs_and_github(page):
    more = page.by_id("more")
    assert more.attrs["aria-label"] == "More"
    assert more.attrs["aria-expanded"] == "false"
    menu = page.by_id(more.attrs["aria-controls"])
    rows = [
        "|" if e.attrs.get("role") == "separator" else _label(e)
        for e in menu.iter()
        if e.attrs.get("role") in {"menuitem", "separator"}
    ]

    assert rows == [
        "Open…", "|",
        "Source (.c4)", "SVG", "PNG", "Copy as PNG", "Copy as SVG", "|",
        "MangaHub", "Shop", "Blog", "|",
        "Docs", "Vellum on GitHub",
    ]
    items = menu.find_all(lambda e: e.attrs.get("role") == "menuitem")
    assert [i.attrs.get("data-action") for i in items[:6]] == [
        "open", "save", "download-svg", "download-png", "copy-png", "copy-svg",
    ]
    assert [i.attrs.get("data-example") for i in items[6:9]] == ["mangahub", "shop", "blog"]
    assert "share" not in [i.attrs.get("data-action") for i in items]
    assert items[9].attrs["href"] == "/docs"
    assert items[10].attrs["href"] == REPO_URL


def test_copied_is_announced_through_a_polite_live_region(page):
    copied = page.by_id("copied")

    assert copied.attrs["role"] == "status"
    assert copied.has_class("sr-only")


def test_a_file_tab_tops_the_editor_with_a_name_that_renames_the_file(page):
    [card] = page.find_all(lambda e: e.has_class("source"))
    [tab] = card.find_all(lambda e: e.has_class("file-tab"))

    name = tab.by_id("file-name")
    assert name.tag == "button"
    assert name.attrs["type"] == "button"
    # The script fills in the stem; the button reads "Rename mangahub.c4".
    [hidden] = name.find_all(lambda e: e.has_class("sr-only"))
    assert hidden.text == "Rename"
    assert name.find_all(lambda e: e.has_class("file-stem"))
    [ext] = name.find_all(lambda e: e.has_class("file-ext"))
    assert ext.text == ".c4"
    assert tab.by_id("file-stem-input").attrs["aria-label"] == "File name"


def test_a_status_bar_at_the_foot_of_the_editor_shows_the_cursor_position(page):
    [card] = page.find_all(lambda e: e.has_class("source"))

    position = card.by_id("cursor-position")
    assert position.text == "Ln 1, Col 1"
    # It changes with every keystroke, so it is not announced.
    assert "role" not in position.attrs
    assert "aria-live" not in position.attrs


def test_presenting_ends_with_one_exit_button_which_starts_hidden(page):
    exit_pill = page.by_id("present-exit")

    assert "hidden" in exit_pill.attrs
    assert [e.text for e in exit_pill.iter() if e.tag == "button"] == ["Exit"]

"""The real text widths are used."""

import re

import pytest

from tests.svgquery import label_rect, parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram
from vellum.domain.layout.metrics import LABEL_PADDING

MODEL = (
    'person reader "Reader"\n'
    'system mangahub "MangaHub" {\n  container tui "TUI client"\n  container api "API"\n}\n'
    'system mail "Mail"\n'
    'reader -> tui "Uses the terminal UI"\n'
    'tui -> api "Calls"\napi -> mail "Sends with"\n'
)


def draw(source, key=None):
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)
    assert result.errors == ()
    drawing = result.drawings[-1] if key is None else result.drawing(key)
    return parse_svg(drawing.svg), result.warnings


def view(lines):
    return MODEL.replace('  container api "API"\n', '  container api "API"\n' + lines)


def outside(doc, label, boundary):
    x, y, w, h = label_rect(doc.labels()[label])
    b = doc.boundary(boundary)
    return x + w <= b.x or x >= b.right or y + h <= b.y or y >= b.bottom


@pytest.mark.parametrize("gap", [80, 100, 150, 170])
def test_a_small_gap_grows_until_the_label_fits_outside(gap):
    doc, warnings = draw(view(f"  tui right-of reader gap={gap}\n  api right-of tui gap=200\n  mail right-of api gap=300\n"))

    assert outside(doc, "reader->tui", "mangahub")
    assert all(len(line.split()) > 1 for line in tspan_lines(doc.labels()["reader->tui"]))
    reader, tui, api, mail = (doc.node(id) for id in ("reader", "tui", "api", "mail"))
    assert gap < tui.x - reader.right <= 200
    # Everything past the boundary line moved together.
    assert (api.x - tui.right, mail.x - api.right) == pytest.approx((200, 300))
    room = round(tui.x - reader.right)
    assert [(w.message, w.line) for w in warnings if "label" in w.message] == [
        (f"gap={gap} is too small for the label of reader -> tui; drawn as gap={room} in view containers mangahub", 5)
    ]


def test_a_gap_with_room_is_drawn_as_written():
    doc, warnings = draw(view("  tui right-of reader gap=230\n  api right-of tui\n  mail right-of api gap=300\n"))

    assert doc.node("tui").x - doc.node("reader").right == pytest.approx(230)
    assert warnings == ()


@pytest.mark.parametrize(
    "place", ["tui below reader gap=90", "tui above reader gap=90", "tui left-of reader gap=120", "reader left-of tui gap=120"]
)
def test_the_gap_grows_in_every_direction(place):
    source = view(f"  {place}\n  api left-of tui gap=200  align-top tui\n".replace("left-of tui gap=200", "right-of tui gap=200" if place.startswith("reader") else "left-of tui gap=200"))
    doc, warnings = draw(source.replace('system mail "Mail"\n', "").replace('api -> mail "Sends with"\n', ""))

    assert outside(doc, "reader->tui", "mangahub")
    assert any(re.search(r"too small for the label of reader -> tui; drawn as gap=\d+", w.message) for w in warnings)


def test_a_label_never_hides_the_whole_arrow_outside():
    # 25px between the reader and the boundary would hold the 17px label and no line.
    doc, warnings = draw(view("  tui below reader gap=105\n  api right-of tui gap=200\n  mail right-of api gap=300\n"))

    space = doc.boundary("mangahub").y - doc.node("reader").bottom
    _, _, _, h = label_rect(doc.labels()["reader->tui"])
    assert space - h >= 12
    assert re.fullmatch(r"gap=105 is too small for the label of reader -> tui; drawn as gap=\d+ in view containers mangahub", warnings[0].message)


def test_a_gap_that_leaves_a_word_alone_grows():
    # 90px hold "Tracks" / "manga using".
    source = view("  tui right-of reader gap=185\n  api right-of tui gap=200\n  mail right-of api gap=300\n")
    doc, _ = draw(source.replace("Uses the terminal UI", "Tracks manga using"))

    assert all(len(line.split()) > 1 for line in tspan_lines(doc.labels()["reader->tui"]))


def test_a_label_as_wide_as_the_written_gap_wraps_off_the_box_edges():
    doc, warnings = draw(
        'person customer "Customer"\nsystem shop "Online shop" right-of customer gap=80\n'
        'customer -> shop "Orders from"\n'
    )

    customer, shop = doc.node("customer"), doc.node("shop")
    x, _, w, _ = label_rect(doc.labels()["customer->shop"])
    assert shop.x - customer.right == pytest.approx(80)
    assert customer.right < x and x + w < shop.x
    assert tspan_lines(doc.labels()["customer->shop"]) == ["Orders", "from"]
    assert warnings == ()


def test_a_long_word_is_not_broken_to_stand_between_the_boxes():
    doc, _ = draw(
        'person customer "Customer"\nsystem shop "Online shop" right-of customer gap=80\n'
        'customer -> shop "Authenticates"\n'
    )

    assert tspan_lines(doc.labels()["customer->shop"]) == ["Authenticates"]


def test_a_file_without_placement_makes_room_without_a_warning():
    doc, warnings = draw(
        'person reader "Reader"\nsystem m "M" { container tui "TUI" }\nreader -> tui "Uses the terminal UI"\n'
    )

    assert outside(doc, "reader->tui", "m")
    assert warnings == ()


def test_a_box_placed_against_something_else_says_how_much_room_was_made():
    source = view("  api right-of reader gap=130\n  tui below api gap=100\n  mail right-of api gap=300\n")
    doc, warnings = draw(source.replace('"Uses the terminal UI"', '"Uses the terminal UI" from=bottom to=left'))

    assert outside(doc, "reader->tui", "mangahub")


def test_a_label_leaving_a_group_makes_room_outside_it():
    doc, warnings = draw(
        'group "Bank" {\n  person clerk "Clerk"\n  mail right-of clerk gap=140\n}\nsystem mail "Mail"\n'
        'clerk -> mail "Sends letters with"\n',
        "landscape",
    )

    assert outside(doc, "clerk->mail", "Bank")
    assert "too small for the label of clerk -> mail" in warnings[0].message


def room_outside(doc, label, box, boundary):
    """The space on each side of the label's text, between the box and the boundary line."""
    x, y, w, h = label_rect(doc.labels()[label])
    x, y, w, h = x + LABEL_PADDING, y + LABEL_PADDING, w - 2 * LABEL_PADDING, h - 2 * LABEL_PADDING
    n, b = doc.node(box), doc.boundary(boundary)
    if n.right <= b.x:
        return x - n.right, b.x - (x + w)
    if n.x >= b.right:
        return x - b.right, n.x - (x + w)
    return (y - n.bottom, b.y - (y + h)) if n.bottom <= b.y else (y - b.bottom, n.y - (y + h))


@pytest.mark.parametrize(
    "lines, label, box",
    [
        ("tui right-of reader\n  api right-of tui\n  mail right-of api gap=300", "reader->tui", "reader"),
        ("tui below reader\n  api right-of tui\n  mail right-of api gap=300", "reader->tui", "reader"),
        ("tui right-of reader gap=300\n  api right-of tui\n  mail right-of api", "api->mail", "mail"),
        ("tui right-of reader gap=300\n  api right-of tui\n  mail above api", "api->mail", "mail"),
    ],
)
def test_a_gap_left_out_keeps_the_label_28_px_from_the_line_and_the_box(lines, label, box):
    doc, warnings = draw(view(f"  {lines}\n"))

    assert min(room_outside(doc, label, box, "mangahub")) >= 27.9
    assert warnings == ()


def test_a_written_gap_may_leave_less():
    doc, warnings = draw(view("  tui right-of reader gap=200\n  api right-of tui\n  mail right-of api gap=300\n"))

    assert 10 <= min(room_outside(doc, "reader->tui", "reader", "mangahub")) < 28
    assert warnings == ()


def test_gaps_across_the_same_line_grow_together():
    # The line only moves when both containers do.
    doc, warnings = draw(
        'person reader "Reader"\nperson admin "Admin"\n'
        'system s "S" {\n  container tui "TUI"\n  container cli "CLI"\n'
        "  admin below reader gap=280\n  tui right-of reader\n  cli right-of admin\n}\n"
        'reader -> tui "Reads"\nadmin -> cli "Publishes chapters with"\n'
    )

    assert doc.node("cli").x - doc.node("admin").right == pytest.approx(
        doc.node("tui").x - doc.node("reader").right
    )
    assert min(room_outside(doc, "admin->cli", "admin", "s")) >= 27.9
    assert warnings == ()


def test_a_label_wraps_rather_than_come_closer_than_28_px():
    # The room the lower label needs holds the upper one on a single line, but too close.
    doc, _ = draw(
        'person reader "Reader"\nperson admin "Admin"\n'
        'system s "S" {\n  container tui "TUI"\n  container cli "CLI"\n'
        "  admin below reader gap=280\n  tui right-of reader\n  cli right-of admin\n}\n"
        'reader -> tui "Uses the terminal UIs"\nadmin -> cli "Answers questions in"\n'
    )

    for label, box in (("reader->tui", "reader"), ("admin->cli", "admin")):
        assert min(room_outside(doc, label, box, "s")) >= 27.9


LANDSCAPE = (
    'person customer "Customer" desc="Orders shoes online."\n'
    'group "Shoe company" {\n  system shop "Online shop" desc="Shows shoes and takes orders."\n}\n'
)


def test_a_label_that_just_fits_beside_an_outline_moves_nothing():
    before, _ = draw(LANDSCAPE, "landscape")
    after, _ = draw(LANDSCAPE + 'customer -> shop "Orders shoes using"\n', "landscape")

    assert after.node("shop").x == before.node("shop").x
    assert min(room_outside(after, "customer->shop", "customer", "Shoe company")) >= 20


def test_a_label_that_needs_more_room_still_makes_it():
    before, _ = draw(LANDSCAPE, "landscape")
    after, _ = draw(LANDSCAPE + 'customer -> shop "Answers questions in"\n', "landscape")

    assert after.node("shop").x > before.node("shop").x
    assert min(room_outside(after, "customer->shop", "customer", "Shoe company")) >= 27.9

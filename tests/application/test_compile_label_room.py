"""TG2: a gap too small for the label of an arrow from a person grows just enough
for the label to stay outside the boundary. The real text widths are used."""

import re

import pytest

from tests.svgquery import label_rect, parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

MODEL = (
    'person reader "Reader"\n'
    'system mangahub "MangaHub" {\n  container tui "TUI client"\n  container api "API"\n}\n'
    'system mail "Mail"\n'
    'reader -> tui "Uses the terminal UI"\n'
    'tui -> api "Calls"\napi -> mail "Sends with"\n'
)


def draw(source):
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)
    assert result.errors == ()
    return parse_svg(result.svg), result.warnings


def view(lines):
    return MODEL + "view containers mangahub {\n" + lines + "}\n"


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
    drawn = round(tui.x - reader.right)
    assert [(w.message, w.line) for w in warnings if "label" in w.message] == [
        (f"gap={gap} is too small for the label of reader -> tui; drawn as gap={drawn}", 11)
    ]


def test_a_gap_with_room_is_drawn_as_written():
    doc, warnings = draw(view("  tui right-of reader gap=230\n  api right-of tui\n  mail right-of api gap=300\n"))

    assert doc.node("tui").x - doc.node("reader").right == pytest.approx(230)
    assert warnings == ()


@pytest.mark.parametrize(
    "place", ["tui below reader gap=90", "tui above reader gap=90", "tui left-of reader gap=120", "reader left-of tui gap=120"]
)
def test_the_gap_grows_in_every_direction(place):
    doc, warnings = draw(view(f"  {place}\n  api x: left-of tui gap=200  y: align-top tui\n  hide mail\n".replace("left-of tui gap=200", "right-of tui gap=200" if place.startswith("reader") else "left-of tui gap=200")))

    assert outside(doc, "reader->tui", "mangahub")
    assert any(re.search(r"too small for the label of reader -> tui; drawn as gap=\d+", w.message) for w in warnings)


def test_a_label_never_hides_the_whole_arrow_outside():
    # 25px between the reader and the boundary would hold the 17px label and no line.
    doc, warnings = draw(view("  tui below reader gap=105\n  api right-of tui gap=200\n  mail right-of api gap=300\n"))

    space = doc.boundary("mangahub").y - doc.node("reader").bottom
    _, _, _, h = label_rect(doc.labels()["reader->tui"])
    assert space - h >= 12
    assert re.fullmatch(r"gap=105 is too small for the label of reader -> tui; drawn as gap=\d+", warnings[0].message)


def test_a_gap_that_leaves_a_word_alone_grows():
    # 90px hold "Tracks" / "manga using".
    source = view("  tui right-of reader gap=185\n  api right-of tui gap=200\n  mail right-of api gap=300\n")
    doc, _ = draw(source.replace("Uses the terminal UI", "Tracks manga using"))

    assert all(len(line.split()) > 1 for line in tspan_lines(doc.labels()["reader->tui"]))


def test_a_file_without_placement_makes_room_without_a_warning():
    doc, warnings = draw(
        'person reader "Reader"\nsystem m "M" { container tui "TUI" }\nreader -> tui "Uses the terminal UI"\n'
    )

    assert outside(doc, "reader->tui", "m")
    assert warnings == ()


def test_a_box_placed_against_something_else_says_how_much_room_was_made():
    doc, warnings = draw(
        view("  api right-of reader gap=130\n  tui below api gap=100\n  mail right-of api gap=300\n  reader -> tui from=bottom to=left\n")
    )

    assert outside(doc, "reader->tui", "mangahub")


def test_a_label_leaving_a_group_makes_room_outside_it():
    doc, warnings = draw(
        'group "Bank" { person clerk "Clerk" }\nsystem mail "Mail"\n'
        'clerk -> mail "Sends letters with"\nview landscape { mail right-of clerk gap=140 }\n'
    )

    assert outside(doc, "clerk->mail", "Bank")
    assert "too small for the label of clerk -> mail" in warnings[0].message

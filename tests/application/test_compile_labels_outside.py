"""The label of an arrow that crosses a frame stands outside it, and its background touches no line."""

import pytest

from tests.svgquery import label_rect, parse_svg
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

BOXES = 'person u "User"\nsystem s "Shop" {{ container c "test"{c} }}\nsystem pay "Payments"{pay}\n'
OUT = 'c -> pay "test label"\n'
IN = 'pay -> c "test label"\n'
FROM_PERSON = 'u -> c "test label"\n'


def draw(source):
    result = CompileDiagram(
        AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()
    ).execute(source)
    assert result.errors == ()
    return parse_svg(result.svg), result.warnings


def boxes(c="", pay=""):
    return BOXES.format(c=c, pay=pay)


def assert_clear(doc, edge, *frames):
    """5 px from the outline of every box and frame, and outside ``frames``."""
    x, y, w, h = label_rect(doc.labels()[edge])
    for box in (*doc.nodes(), *(doc.boundary(id) for id in frames)):
        apart = max(box.x - (x + w), x - box.right, box.y - (y + h), y - box.bottom)
        assert apart >= 5, (edge, box.id)


@pytest.mark.parametrize("arrow", [OUT, IN])
def test_the_label_stands_between_the_frame_and_the_box(arrow):
    doc, warnings = draw(boxes() + FROM_PERSON + arrow)

    assert_clear(doc, "u->c", "s")
    assert_clear(doc, "c->pay" if arrow is OUT else "pay->c", "s")
    assert warnings == ()


@pytest.mark.parametrize("arrow", [OUT, IN])
@pytest.mark.parametrize("place", ["right-of", "left-of", "below", "above"])
def test_it_stands_outside_on_every_side(arrow, place):
    doc, warnings = draw(boxes(pay=f" {place} c").replace('person u "User"\n', "") + arrow)

    assert_clear(doc, "c->pay" if arrow is OUT else "pay->c", "s")
    assert warnings == ()


def test_a_written_gap_without_the_room_grows_with_a_warning():
    doc, warnings = draw(boxes(" right-of u gap=300", " right-of c gap=150") + OUT)

    assert_clear(doc, "c->pay", "s")
    [warning] = warnings
    assert warning.message.startswith("gap=150 is too small for the label of c -> pay; drawn as gap=")


@pytest.mark.parametrize("arrow", ["a -> b", "b -> a"])
def test_between_two_frames_it_stands_outside_both(arrow):
    doc, warnings = draw(
        'system s "Shop" { container a "A" }\nsystem t "Bank" { container b "B" }\n'
        f'{arrow} "charges the cards of"\n'
    )

    assert_clear(doc, arrow.replace(" ", ""), "s", "t")
    assert warnings == ()


def test_in_a_containers_view():
    doc, warnings = draw(boxes() + FROM_PERSON + OUT + "view containers s\n")

    assert_clear(doc, "u->c", "s")
    assert_clear(doc, "c->pay", "s")
    assert warnings == ()

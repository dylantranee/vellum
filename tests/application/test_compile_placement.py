import pytest

from tests.svgquery import parse_svg
from vellum.domain.layout.metrics import person_body_top


def test_right_of_with_gap_places_beside_and_centers_vertically(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader" desc="Tracks manga and chats."\n'
        'container tui "TUI client" right-of reader gap=140\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    reader, tui = doc.node("reader"), doc.node("tui")
    assert tui.x == reader.right + 140
    body = reader.y + person_body_top(reader.w)
    assert tui.y + tui.h / 2 == pytest.approx((body + reader.bottom) / 2, abs=0.01)


def test_axis_prefixed_constraints_set_x_and_y_independently(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'container tui "TUI client" right-of reader gap=140\n'
        'container backend "Backend" x: right-of tui gap=190 y: below tui gap=80\n'
        'container redis "Redis" x: right-of backend gap=200 y: align-top tui\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    tui, backend, redis = doc.node("tui"), doc.node("backend"), doc.node("redis")
    assert backend.x == tui.right + 190
    assert backend.y == pytest.approx(tui.bottom + 80)
    assert redis.x == backend.right + 200
    assert redis.y == tui.y


def test_absolute_coordinates_place_a_node_relative_to_the_origin(compile_diagram):
    # a is an unconstrained root at the origin; b sits at (500, 300).
    result = compile_diagram.execute(
        'person a "A"\n'
        'person b "B" x: 500 y: 300\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    a, b = doc.node("a"), doc.node("b")
    assert (b.x - a.x, b.y - a.y) == (500, 300)

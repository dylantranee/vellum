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


def test_two_placements_set_x_and_y_independently(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'container tui "TUI client" right-of reader gap=140\n'
        'container backend "Backend" right-of tui gap=190 below tui gap=80\n'
        'container redis "Redis" right-of backend gap=200 align-top tui\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    tui, backend, redis = doc.node("tui"), doc.node("backend"), doc.node("redis")
    assert backend.x == tui.right + 190
    assert backend.y == pytest.approx(tui.bottom + 80)
    assert redis.x == backend.right + 200
    assert redis.y == tui.y

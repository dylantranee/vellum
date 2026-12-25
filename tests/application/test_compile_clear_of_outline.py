"""A gap that is not written grows until the box is at least 80 px clear of an outline between
it and the box it is placed against."""

import pytest

from tests.svgquery import parse_svg

MODEL = (
    'system s "Shop" {\n'
    '  container web "Web"\n'
    '  container db "Database"\n'
    "}\n"
    'system desk "Desk"\n'
    'system other "Other"\n'
    'desk -> db "looks up"\n'
    'other -> web "asks"\n'
)


def shop(*lines):
    return MODEL + "view containers s {\n  " + "\n  ".join(lines) + "\n}\n"


@pytest.fixture
def draw(compile_diagram):
    def draw(source):
        result = compile_diagram.execute(source)
        assert result.errors == ()
        return parse_svg(result.drawings[-1].svg)

    return draw


@pytest.fixture
def error(compile_diagram):
    def error(source):
        [error] = compile_diagram.execute(source).errors
        return error

    return error


@pytest.mark.parametrize(
    "containers, line, room",
    [
        ("db right-of web gap=100", "desk left-of db", lambda box, s: s.x - box.right),
        ("web right-of db gap=100", "desk right-of db", lambda box, s: box.x - s.right),
        ("db below web gap=100", "desk above db", lambda box, s: s.y - box.bottom),
        ("web below db gap=100", "desk below db", lambda box, s: box.y - s.bottom),
    ],
)
def test_a_box_placed_against_a_container_lands_outside_its_system(draw, containers, line, room):
    doc = draw(shop(containers, line, "other right-of web gap=2800"))

    # Up to 60 px more for the label.
    assert 79.9 < room(doc.node("desk"), doc.boundary("s")) <= 140


def test_what_is_placed_against_the_moved_box_follows_it(draw):
    doc = draw(shop("db right-of web gap=100", "desk left-of db", "other below desk gap=100"))

    desk, other = doc.node("desk"), doc.node("other")
    assert other.x + other.w / 2 == pytest.approx(desk.x + desk.w / 2)


def test_a_box_inside_two_outlines_moves_away_from_the_one_outside(draw):
    doc = draw(
        'person u "User"\n'
        'system s "Shop" {\n  container api "API" {\n    component cart "Cart"\n  }\n  container web "Web"\n}\n'
        'u -> cart "adds"\nweb -> cart "asks"\n'
        "view components api {\n  cart right-of u\n  web below cart\n}\n"
    )

    assert doc.boundary("s").x - doc.node("u").right >= 79.9


def test_a_gap_left_out_is_measured_from_the_outline_in_it(draw):
    doc = draw(
        'system s "Shop" {\n  container web "Web"\n  container db "Database" below web\n}\n'
        'system desk "Desk" right-of web\ndesk -> db "looks up"\n'
    )

    outline = doc.boundary("s")
    assert doc.node("desk").x - (outline.x + outline.w) == pytest.approx(180)


def test_a_written_gap_is_measured_from_the_box(draw):
    doc = draw(
        'system s "Shop" {\n  container web "Web"\n}\n'
        'system desk "Desk" right-of web gap=200\ndesk -> web "looks up"\n'
    )

    assert doc.node("desk").x - doc.node("web").right == pytest.approx(200)


def test_the_gap_left_out_grows_when_the_other_one_is_written(draw):
    doc = draw(
        shop("db right-of web gap=100", "desk left-of db below db gap=10", "other right-of web gap=2800")
    )

    assert doc.node("desk").right < doc.boundary("s").x
    assert doc.node("desk").y - doc.node("db").bottom == pytest.approx(10)


def test_a_written_gap_stays_an_error_that_says_how_to_fix_it(error):
    found = error(shop("db right-of web gap=300", "desk left-of db gap=10", "other right-of web gap=2800"))

    assert found.message == "'desk' overlaps system 's'"
    assert found.hint == "use a larger gap, or leave gap= out"


def test_an_overlap_that_no_gap_can_fix_has_no_hint(error):
    found = error(
        shop("db right-of web gap=900 below web gap=300", "desk align-left web align-middle db", "other right-of web gap=2800")
    )

    assert found.message == "'desk' overlaps system 's'"
    assert found.hint is None


def test_a_box_moved_onto_another_is_still_an_error(error):
    found = error(
        shop("db right-of web gap=100", "other left-of web gap=196", "desk left-of db")
    )

    assert found.message in ("'desk' overlaps 'other'", "'other' overlaps 'desk'")

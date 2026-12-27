import pytest

from tests.svgquery import parse_svg

PEOPLE = 'person reader "Reader"\nperson admin "Admin"\n'
ARROWS = 'reader -> tui "Uses"\nadmin -> release "Runs"\ntui -> backend "Calls"\nrelease -> backend "Posts to"\n'


def source(tui="", backend="", release="", more=""):
    return (
        PEOPLE + 'system hub "Hub" {\n'
        f'  container tui "TUI" {tui}\n  container backend "Backend" {backend}\n'
        f'  container release "Release" {release}\n{more}}}\n' + ARROWS
    )


@pytest.fixture
def draw(compile_diagram):
    def draw(text, key="containers-hub"):
        result = compile_diagram.execute(text)
        assert (result.errors, result.warnings) == ((), ())
        return parse_svg(result.drawing(key).svg)

    return draw


def test_placing_one_box_leaves_the_others_in_their_column_and_row(draw):
    doc = draw(source(release="below tui"))

    reader, admin, tui, backend, release = (
        doc.node(id) for id in ("reader", "admin", "tui", "backend", "release")
    )
    assert reader.x == admin.x and reader.bottom < admin.y
    assert reader.right < tui.x < tui.right < backend.x
    assert tui.y == pytest.approx(backend.y)
    assert release.y == pytest.approx(tui.bottom + 100)


def test_the_result_is_that_of_writing_the_positions_out(draw):
    def at(doc):
        return {n.id: (round(n.x), round(n.y)) for n in doc.nodes()}

    short = draw(source(release="below tui"))
    long = draw(source(tui="right-of reader", backend="right-of tui", release="below tui"))

    assert short.node("backend").y == pytest.approx(long.node("backend").y)
    assert at(short)["reader"] == at(long)["reader"]


def test_a_box_placed_in_the_row_moves_the_next_one_along(compile_diagram):
    result = compile_diagram.execute(source(release="right-of tui"))

    assert result.errors == ()
    doc = parse_svg(result.drawing("containers-hub").svg)
    tui, backend, release = (doc.node(id) for id in ("tui", "backend", "release"))
    assert tui.right < release.x < release.right < backend.x
    assert tui.y == pytest.approx(release.y) == pytest.approx(backend.y)


def test_a_box_placed_only_by_its_height_keeps_its_spot_in_the_row(compile_diagram):
    result = compile_diagram.execute(source(backend="align-middle admin"))

    doc = parse_svg(result.drawing("containers-hub").svg)
    assert result.errors == ()
    assert doc.node("tui").right < doc.node("backend").x < doc.node("release").x
    assert doc.node("backend").y > doc.node("tui").bottom


def test_a_member_that_cannot_stay_in_the_row_goes_below_inside_its_system(compile_diagram):
    text = source(tui="right-of reader").replace(
        ARROWS, 'system pay "Pay" right-of tui\ntui -> pay "Charges"\n' + ARROWS
    )
    result = compile_diagram.execute(text)

    assert result.errors == ()
    doc = parse_svg(result.drawing("containers-hub").svg)
    assert doc.boundary("hub").x + doc.boundary("hub").w < doc.node("pay").x
    assert doc.node("backend").y > doc.node("tui").bottom


def test_a_landscape_keeps_its_row_too(draw):
    text = 'group "G" {\n  system a "A"\n  system b "B"\n  system c "C"\n  c below a\n}\na -> b "Asks"\n'
    doc = draw(text, "landscape")

    a, b, c = (doc.node(id) for id in "abc")
    assert a.y == pytest.approx(b.y) and a.right < b.x
    assert c.y > a.bottom


@pytest.mark.parametrize(
    "text",
    [
        'person p "P"\nperson q "Q"\nperson r "R"\nsystem s "S" {\n  container a "A"\n'
        '  container b "B" below q\n}\np -> a "Uses"\nq -> b "Uses"\nr -> a "Uses"\n',
        'system s "S" {\n  container a "A"\n  container b "B"\n}\n'
        'system x "X" left-of b gap=200\nx -> b "Asks"\na -> b "Asks"\n',
    ],
    ids=["a member below a person", "a system in the middle of the row"],
)
def test_a_placement_the_row_has_no_room_for_is_still_drawn(compile_diagram, text):
    assert compile_diagram.execute(text).errors == ()

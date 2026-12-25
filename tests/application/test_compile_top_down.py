"""A diagram written from the top down draws at every step, and says what it leaves out."""

import pytest

from tests.svgquery import parse_svg

ARROWS = (
    'customer -> shop "Buys shoes in"\nagent -> shop "Looks up orders in"\n'
    'shop -> stripe "Charges cards with"\n'
)


def people_and_systems(agent="", shop="", stripe="", inside=""):
    return (
        f'person customer "Customer"\nperson agent "Support agent"{agent}\n'
        f'system shop "Shop"{shop} {{\n{inside}}}\nsystem stripe "Stripe"{stripe}\n'
    )


WEB = '  container web "Web app"\n'
PLACED = {"agent": " below customer", "shop": " right-of customer", "stripe": " right-of shop"}


def ids(doc):
    return [node.id for node in doc.nodes()]


def messages(result):
    assert result.errors == ()
    return [warning.message for warning in result.warnings]


@pytest.mark.parametrize("placed", [{}, PLACED], ids=["unplaced", "placed"])
def test_the_first_container_adds_a_drawing_and_leaves_the_first_as_it_was(compile_diagram, placed):
    before = compile_diagram.execute(people_and_systems(**placed) + ARROWS)
    after = compile_diagram.execute(people_and_systems(**placed, inside=WEB) + ARROWS)

    assert messages(before) == messages(after) == []
    assert [d.label for d in after.drawings] == ["Context", "Containers"]
    assert after.drawings[0].svg == before.svg
    assert ids(parse_svg(after.drawings[1].svg)) == ["web"]


def test_writing_the_made_views_out_draws_the_same(compile_diagram):
    source = people_and_systems(**PLACED, inside=WEB) + ARROWS + 'customer -> web "Browses"\n'
    made = compile_diagram.execute(source)
    written = compile_diagram.execute(source + "view context shop\nview containers shop\n")

    assert messages(written) == []
    assert written.drawings == made.drawings


@pytest.mark.parametrize("view", ["context shop", "containers shop"])
def test_writing_one_view_keeps_the_others(compile_diagram, view):
    source = people_and_systems(inside=WEB) + ARROWS

    result = compile_diagram.execute(source + f"view {view}\n")

    assert messages(result) == []
    assert result.drawings == compile_diagram.execute(source).drawings


def test_the_arrows_of_a_system_outside_the_written_context_are_one_warning(compile_diagram):
    result = compile_diagram.execute(people_and_systems(inside=WEB) + ARROWS + "view context stripe\n")

    assert messages(result) == ["arrows that join 'shop' itself are not drawn; add view context shop"]
    assert (result.warnings[0].line, result.warnings[0].col) == (7, 1)


def test_no_room_for_an_arrow_outside_the_views_is_one_warning(compile_diagram):
    source = 'person a "A"\nsystem s "S" { container c "C" }\nsystem t "T" right-of a gap=0\na -> t "x"\na -> c "y"\nt -> c "z"\n'

    assert messages(compile_diagram.execute(source)).count("no room for the arrow a -> t") == 1

"""A column whose boxes are placed only against each other stays centred on the scope."""

import pytest

from tests.svgquery import drawn
from vellum.domain.layout.metrics import person_body_top


def middle(node):
    top = node.y + person_body_top(node.w) if node.kind == "person" else node.y
    return (top + node.bottom) / 2


PEOPLE = 'person reader "Reader"\nperson admin "Admin"{0}\nperson guest "Guest"{1}\n'
REST = (
    'system hub "Hub"\nsystem lists "Lists"\n'
    'reader -> hub "Reads"\nadmin -> hub "Runs"\nhub -> lists "Asks"\n'
)


@pytest.fixture
def draw(compile_diagram):
    def draw(source):
        result = compile_diagram.execute(source)
        assert result.errors == ()
        return drawn(result, source)

    return draw


@pytest.mark.parametrize(
    "admin, guest",
    [(" below reader", " below admin"), (" above reader", ""), ("", " below admin"), (" below reader gap=300", "")],
)
def test_people_placed_against_each_other_stand_around_the_system(draw, admin, guest):
    doc = draw(PEOPLE.format(admin, guest) + REST)

    people = [middle(doc.node(id)) for id in ("reader", "admin", "guest")]
    assert (min(people) + max(people)) / 2 == pytest.approx(middle(doc.node("hub")), abs=0.05)
    assert middle(doc.node("lists")) == pytest.approx(middle(doc.node("hub")), abs=0.05)


def test_so_do_the_external_systems(draw):
    doc = draw(
        'person p "P"\nsystem hub "Hub"\nsystem a "A"\nsystem b "B" below a\np -> hub "x"\nhub -> a "y"\nhub -> b "z"\n'
    )

    assert (middle(doc.node("a")) + middle(doc.node("b"))) / 2 == pytest.approx(middle(doc.node("hub")), abs=0.05)


def test_a_person_placed_against_the_system_leaves_the_others_where_they_were(draw):
    doc = draw(PEOPLE.format(" below hub", "") + REST)

    assert doc.node("admin").y > doc.node("hub").bottom
    people = [middle(doc.node(id)) for id in ("reader", "guest")]
    assert sum(people) / 2 == pytest.approx(middle(doc.node("hub")), abs=0.05)

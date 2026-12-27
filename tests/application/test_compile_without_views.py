import pytest
from tests.svgquery import parse_svg

CONTEXT = (
    'person reader "Reader"\n'
    'person admin "Admin"\n'
    'system hub "Hub"\n'
    'system lists "Lists"\n'
    'system mail "Mail"\n'
    'reader -> hub "Searches"\n'
    'admin -> hub "Publishes"\n'
    'hub -> lists "Reads"\n'
    'hub -> mail "Sends with"\n'
)


def drawn(compile_diagram, source):
    result = compile_diagram.execute(source)
    assert (result.errors, result.warnings) == ((), ())
    return result.svg


@pytest.mark.parametrize("block", ["", " {}"])
def test_a_file_with_no_containers_is_drawn_as_the_context_of_its_first_system(compile_diagram, block):
    n = parse_svg(drawn(compile_diagram, CONTEXT.replace('"Hub"', f'"Hub"{block}'))).node

    assert n("reader").x == n("admin").x and n("lists").x == n("mail").x
    assert n("reader").right < n("hub").x and n("hub").right < n("lists").x


def test_what_the_first_system_is_not_joined_to_is_drawn_too(compile_diagram):
    doc = parse_svg(drawn(compile_diagram, CONTEXT + 'system idle "Idle"\nperson guest "Guest"\n'))

    assert doc.node("idle").x == doc.node("lists").x
    assert doc.node("guest").x == doc.node("reader").x


def test_a_file_with_only_people_is_still_drawn(compile_diagram):
    doc = parse_svg(drawn(compile_diagram, 'person a "A"\nperson b "B"\n'))

    assert len(doc.nodes()) == 2


def test_placement_beside_a_declaration_places_the_box_in_the_context(compile_diagram):
    placed = 'person a "A"\nsystem s "S"\nsystem t "T" below s gap=200\na -> s "Uses"\ns -> t "Calls"\n'

    n = parse_svg(drawn(compile_diagram, placed)).node

    assert n("t").y == pytest.approx(n("s").bottom + 200)
    assert n("a").right < n("s").x

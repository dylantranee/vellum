"""A placement line in the braces of a container or a system is for the drawing of its inside."""

import pytest

from tests.svgquery import parse_svg

SOURCE = (
    'person p "P"\n'
    'system s "S" {{\n'
    '  container web "Web"\n'
    '  container api "API" {{\n'
    '    component auth "Auth"\n'
    '    component lib "Lib" below auth\n'
    '    lib -> db "Reads"\n'
    '    web -> auth "Signs in"\n{api}'
    '  }}\n'
    '  container db "DB" {db}\n'
    '  p -> web "Uses"\n'
    '  api -> db "Reads"\n{system}'
    '}}\n{after}'
)


def source(api="", db="right-of api", system="", after=""):
    return SOURCE.format(api=api, db=db, system=system, after=after)


@pytest.fixture
def draw(compile_diagram):
    def draw(text, key):
        result = compile_diagram.execute(text)
        assert (result.errors, result.warnings) == ((), ())
        return parse_svg(result.drawing(key).svg)

    return draw


def messages(result):
    return [(p.line, p.col, p.message) for p in (*result.errors, *result.warnings)]


def middle(node):
    return node.y + node.h / 2


def test_in_a_container_it_is_for_the_components_drawing_alone(draw):
    text = source(api="    db right-of lib\n")

    components, containers = draw(text, "components-api"), draw(text, "containers-s")
    assert middle(components.node("db")) == pytest.approx(middle(components.node("lib")))
    assert middle(containers.node("db")) == pytest.approx(middle(containers.node("api")))


def test_it_leaves_the_same_room_beside_the_container_as_the_row(draw):
    doc = draw(source(api="    db right-of lib\n"), "components-api")

    frame = doc.boundary("api")
    assert doc.node("db").x - (frame.x + frame.w) == pytest.approx(180)


def test_it_draws_what_the_same_line_in_a_view_does(compile_diagram):
    inside = compile_diagram.execute(source(api="    db right-of lib gap=200\n    web left-of auth\n"))
    view = compile_diagram.execute(
        source(after="view components api {\n  db right-of lib gap=200\n  web left-of auth\n}\n")
    )

    assert inside.errors == ()
    assert inside.drawings == view.drawings


def test_in_a_system_it_is_for_the_containers_drawing(draw):
    doc = draw(source(system="  db below api\n"), "containers-s")

    assert doc.node("db").y == pytest.approx(doc.node("api").bottom + 100)


def test_it_replaces_the_declaration_and_a_view_replaces_it(draw):
    text = source(system="  db below api\n", after="view containers s {\n  db above api\n}\n")

    doc = draw(text, "containers-s")
    assert doc.node("db").bottom < doc.node("api").y


def test_a_view_line_for_another_box_leaves_it(draw):
    text = source(system="  db below api\n", after="view containers s {\n  api right-of web\n}\n")

    doc = draw(text, "containers-s")
    assert doc.node("db").y > doc.node("api").bottom


def test_one_that_names_what_its_drawing_does_not_show_is_skipped(compile_diagram):
    result = compile_diagram.execute(source(api="    db right-of lib\n    p left-of web\n"))

    assert result.errors == ()
    [(line, col, message)] = messages(result)
    assert (line, col) == (10, 5)
    assert message.startswith("'p' is not in")


def test_one_in_a_container_with_no_components_is_skipped(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" {\n  container web "Web" {\n    db right-of api\n  }\n  container db "DB"\n  container api "API"\n}\n'
    )

    assert result.errors == ()
    assert messages(result) == [(3, 5, "'web' has no components drawing to place 'db' in")]


@pytest.mark.parametrize(
    "line, expected",
    [
        ("db right-of lbi", (9, 17, "unknown element 'lbi'")),
        ("db right-of db", (9, 17, "'db' cannot be placed against itself")),
        ("db right-of lib left-of auth", (9, 21, "'db' is already placed on the x axis")),
        ("db right-of", (9, 16, "expected an element id after 'right-of'")),
    ],
)
def test_a_mistake_in_one_is_one_error_there(compile_diagram, line, expected):
    result = compile_diagram.execute(source(api=f"    {line}\n"))

    assert messages(result) == [expected]


def test_an_overlap_it_causes_is_reported_at_it(compile_diagram):
    result = compile_diagram.execute(source(api="    db right-of auth\n    web right-of auth\n"))

    [error] = result.errors
    assert (error.line, error.col) == (9, 5)


def test_it_may_follow_any_statement_of_the_block(draw):
    text = source(api="    db right-of lib\n    component log \"Log\" below lib\n    web left-of auth\n")

    draw(text, "containers-s")

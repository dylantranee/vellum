"""An external system with no placement is level with the boxes it is connected to."""

import pytest

from tests.svgquery import parse_svg

ROWS = (
    '  container web "Web"\n  container api "API"\n'
    '  container jobs "Jobs" below web\n  container sync "Sync" below api\n'
)


def source(arrows, externals=("x",), rows=ROWS, more=""):
    systems = "".join(f'system {id} "{id.upper()}"\n' for id in externals)
    return f'person p "P"\nsystem s "S" {{\n{rows}}}\n{systems}p -> web "Uses"\n{arrows}{more}'


@pytest.fixture
def draw(compile_diagram):
    def draw(text, key="containers-s"):
        result = compile_diagram.execute(text)
        assert result.errors == ()
        return parse_svg(result.drawing(key).svg)

    return draw


def middle(node):
    return node.y + node.h / 2


def outline_right(doc):
    return doc.boundary("s").x + doc.boundary("s").w


@pytest.mark.parametrize("connected", ["api", "sync"])
def test_it_is_level_with_the_one_box_it_is_connected_to(draw, connected):
    doc = draw(source(f'{connected} -> x "Asks"\n'))

    assert middle(doc.node("x")) == pytest.approx(middle(doc.node(connected)))
    assert doc.node("x").x > outline_right(doc)
    [arrow] = [e for e in doc.edges() if e.target == "x"]
    assert arrow.bends == 0


def test_it_is_in_the_middle_of_several(draw):
    doc = draw(source('api -> x "Asks"\nx -> sync "Tells"\n'))

    assert middle(doc.node("x")) == pytest.approx(
        (middle(doc.node("api")) + middle(doc.node("sync"))) / 2
    )


def test_several_stand_in_one_column_in_the_order_of_what_they_are_connected_to(draw):
    doc = draw(source('sync -> x "Asks"\napi -> y "Asks"\n', ("x", "y")))

    x, y = doc.node("x"), doc.node("y")
    assert x.x == pytest.approx(y.x)
    assert middle(x) == pytest.approx(middle(doc.node("sync")))
    assert middle(y) == pytest.approx(middle(doc.node("api")))


@pytest.mark.parametrize("ids, level", [("xy", "x"), ("xyz", "y"), ("wxyz", "x")])
def test_one_of_those_connected_to_the_same_box_is_level_with_it(draw, ids, level):
    doc = draw(source("".join(f'api -> {id} "Asks"\n' for id in ids), tuple(ids)))

    assert middle(doc.node(level)) == pytest.approx(middle(doc.node("api")))
    assert [doc.node(b).y - doc.node(a).bottom for a, b in zip(ids, ids[1:])] == pytest.approx(
        [100] * (len(ids) - 1)
    )


def test_the_next_one_lines_up_with_the_box_below(draw):
    doc = draw(source('api -> x "Asks"\napi -> y "Asks"\n', ("x", "y")))

    assert middle(doc.node("y")) == pytest.approx(middle(doc.node("sync")))


def test_it_stands_on_the_right_when_nothing_is_placed_and_it_comes_first(draw):
    rows = '  container web "Web"\n  container api "API"\n'
    text = 'system x "X"\n' + source('x -> web "Asks"\n', (), rows)
    doc = draw(text)

    assert doc.node("x").x > outline_right(doc)
    assert middle(doc.node("x")) == pytest.approx(middle(doc.node("web")))


def test_what_is_placed_against_it_comes_along(draw):
    more = 'system y "Y" below x\nsync -> y "Asks"\n'
    doc = draw(source('sync -> x "Asks"\n', more=more))

    assert middle(doc.node("x")) == pytest.approx(middle(doc.node("sync")))
    assert doc.node("y").y == pytest.approx(doc.node("x").bottom + 100)


def test_it_keeps_clear_of_a_placed_one(draw):
    more = 'system y "Y" right-of sync\nsync -> y "Asks"\n'
    doc = draw(source('sync -> x "Asks"\n', more=more))

    x, y = doc.node("x"), doc.node("y")
    assert middle(y) == pytest.approx(middle(doc.node("sync")))
    assert x.y >= y.bottom + 79.9 or x.bottom + 79.9 <= y.y


def test_a_components_drawing_does_it_too(draw):
    rows = (
        '  container web "Web"\n  container api "API" {\n    component a "A"\n'
        '    component b "B" below a\n  }\n'
    )
    doc = draw(source('b -> x "Asks"\nweb -> a "Calls"\n', rows=rows), "components-api")

    assert middle(doc.node("x")) == pytest.approx(middle(doc.node("b")))
    assert doc.node("x").x > outline_right(doc)


@pytest.mark.parametrize("first, second", [("x", "y"), ("y", "x")])
def test_of_two_that_would_be_level_the_one_with_the_first_arrow_goes_on_top(draw, first, second):
    doc = draw(source(f'api -> {first} "Asks"\napi -> {second} "Asks"\n', ("x", "y")))

    assert doc.node(first).bottom < doc.node(second).y

"""RM2: with nothing placed, people stand in a column on the left and everything
else in a row, by its middle, level with the first of them."""

import pytest

from tests.svgquery import parse_svg
from vellum.domain.layout.metrics import person_body_top

SHOP = (
    'person buyer "Buyer" desc="Buys shoes."\nperson clerk "Clerk"\n'
    'system shop "Shop" {\n  container web "Web" desc="one two three four five six seven eight"\n  container api "API"\n}\n'
    'buyer -> web "Orders"\nclerk -> api "Reads"\nweb -> api "Calls"\n'
)


def middle(node):
    top = node.y + person_body_top(node.w) if node.kind == "person" else node.y
    return (top + node.bottom) / 2


@pytest.mark.parametrize("views", ["", "view containers shop\n"])
def test_people_stand_in_a_column_and_the_rest_in_a_row(compile_diagram, views):
    result = compile_diagram.execute(SHOP + views)

    assert (result.errors, result.warnings) == ((), ())
    doc = parse_svg(result.svg)
    buyer, clerk, web, api = (doc.node(id) for id in ("buyer", "clerk", "web", "api"))
    assert clerk.y == pytest.approx(buyer.bottom + 80, abs=0.02)
    assert clerk.x + clerk.w / 2 == pytest.approx(buyer.x + buyer.w / 2)
    assert max(buyer.right, clerk.right) < doc.boundary("shop").x
    assert middle(web) == pytest.approx(middle(api), abs=0.02) == pytest.approx(middle(buyer), abs=0.02)
    assert api.x == pytest.approx(web.right + 80)
    [arrow] = [e for e in doc.edges() if e.source == "buyer"]
    assert arrow.bends == 0
    assert arrow.points[0][1] == pytest.approx(middle(buyer), abs=0.02)


def test_components_in_a_view_with_nothing_placed_do_too(compile_diagram):
    result = compile_diagram.execute(
        'person ann "Ann"\nperson bob "Bob"\n'
        'container api "API" { component a "A"  component b "B" }\n'
        'ann -> a "Uses"\nbob -> b "Uses"\nview components api\n'
    )

    doc = parse_svg(result.svg)
    assert doc.node("ann").x == doc.node("bob").x
    assert middle(doc.node("a")) == pytest.approx(middle(doc.node("ann")), abs=0.02)


def test_one_placed_box_brings_the_row_back(compile_diagram):
    doc = parse_svg(compile_diagram.execute(SHOP.replace('"API"', '"API" below web')).svg)

    assert doc.node("buyer").y == doc.node("clerk").y == doc.node("web").y
    assert doc.node("buyer").x < doc.node("clerk").x < doc.node("web").x


def test_people_alone_stay_in_a_row(compile_diagram):
    doc = parse_svg(compile_diagram.execute('person a "A"\nperson b "B"\n').svg)

    assert doc.node("a").y == doc.node("b").y


def test_a_landscape_keeps_its_row(compile_diagram):
    source = 'person a "A"\nperson b "B"\nsystem s "S"\na -> s "Uses"\nview landscape\n'
    doc = parse_svg(compile_diagram.execute(source).svg)

    assert doc.node("a").y == doc.node("b").y == doc.node("s").y


def test_an_empty_system_stands_in_the_row_too(compile_diagram):
    doc = parse_svg(compile_diagram.execute('person a "A"\nperson b "B"\nsystem s "S" { }\n').svg)

    boundary = doc.boundary("s")
    assert boundary.x > doc.node("b").right
    assert (boundary.y + boundary.bottom) / 2 == pytest.approx(middle(doc.node("a")), abs=0.02)

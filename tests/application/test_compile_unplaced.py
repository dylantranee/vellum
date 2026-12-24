import pytest

from tests.svgquery import label_rect, parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram
from vellum.domain.layout.metrics import person_body_top

SHOP = (
    'person buyer "Buyer" desc="Buys shoes."\nperson clerk "Clerk"\n'
    'system shop "Shop" {\n  container web "Web" desc="one two three four five six seven eight"\n  container api "API"\n}\n'
    'buyer -> web "Orders"\nclerk -> api "Reads"\nweb -> api "Asks"\n'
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
    assert api.x == pytest.approx(web.right + 150)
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


def test_a_landscape_is_one_row_lined_up_by_the_middle(compile_diagram):
    source = 'person a "A"\nperson b "B"\nsystem s "S"\na -> s "Uses"\nview landscape\n'
    doc = parse_svg(compile_diagram.execute(source).svg)

    a, b, s = (doc.node(id) for id in "abs")
    assert a.right < b.x < b.right < s.x
    assert middle(a) == pytest.approx(middle(b), abs=0.02) == pytest.approx(middle(s), abs=0.02)


def test_an_empty_system_stands_in_the_row_too(compile_diagram):
    doc = parse_svg(compile_diagram.execute('person a "A"\nperson b "B"\nsystem s "S" { }\n').svg)

    boundary = doc.boundary("s")
    assert boundary.x > doc.node("b").right
    assert (boundary.y + boundary.bottom) / 2 == pytest.approx(middle(doc.node("a")), abs=0.02)


def draw(source):
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)
    assert (result.errors, result.warnings) == ((), ())
    return parse_svg(result.svg)


def clear_of_boxes(doc, key):
    x, y, w, h = label_rect(doc.labels()[key])
    return all(x + w <= n.x or n.right <= x or y + h <= n.y or n.bottom <= y for n in doc.nodes())


ROW = (
    'system m "M" {\n  container a "A"\n  container b "B"\n  container c "C"\n}\n'
    'a -> b "Reads and writes"\nb -> c "Calls"\n'
)


@pytest.mark.parametrize("views", ["", "view containers m\n"])
def test_the_space_between_two_boxes_grows_for_the_label_between_them(views):
    doc = draw(ROW + views)

    a, b, c = (doc.node(id) for id in "abc")
    assert clear_of_boxes(doc, "a->b")
    assert all(len(line.split()) > 1 for line in tspan_lines(doc.labels()["a->b"]))
    assert b.x - a.right > 150
    assert c.x - b.right == pytest.approx(150)  # "Calls" fits as it is


def test_a_gap_between_two_boxes_is_drawn_as_written():
    source = ROW.replace('"B"', '"B" right-of a gap=90').replace('"C"', '"C" right-of b')
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)

    doc = parse_svg(result.svg)
    assert doc.node("b").x - doc.node("a").right == pytest.approx(90)


def test_two_systems_stand_beside_each_other_without_overlapping():
    doc = draw(
        'person p "P"\nsystem a "A" { container x "X" }\nsystem b "B" { container y "Y" }\ncontainer z "Z"\n'
        'x -> y "Sends paid orders to"\ny -> z "Logs to"\n'
    )

    a, b, z = doc.boundary("a"), doc.boundary("b"), doc.node("z")
    assert doc.node("p").right + 80 <= a.x
    assert a.right + 80 <= b.x
    assert b.right + 80 <= z.x
    x, _, w, _ = label_rect(doc.labels()["x->y"])
    assert a.right <= x and x + w <= b.x


def arrow_left_visible(doc, key):
    x, y, w, h = label_rect(doc.labels()[key])
    [edge] = [e for e in doc.edges() if f"{e.source}->{e.target}" == key]
    (x1, y1), (x2, y2) = edge.points
    if not (y < y1 < y + h):
        return abs(x2 - x1)
    return min(x - min(x1, x2), max(x1, x2) - (x + w))


@pytest.mark.parametrize("group", ["", "g"])
def test_the_space_between_two_systems_grows_when_the_label_would_hide_the_arrow(group):
    systems = 'system a "A"\nsystem b "B"\n'
    declared = f'group "{group}" {{\n{systems}}}\n' if group else systems
    doc = draw(declared + 'a -> b "Reads from"\nview landscape\n')

    assert len(tspan_lines(doc.labels()["a->b"])) == 1
    assert arrow_left_visible(doc, "a->b") >= 16


def test_a_label_that_would_hide_the_arrow_of_a_written_gap_stands_beside_it():
    source = 'system a "A"\nsystem b "B"\na -> b "Reads from"\nview landscape { b right-of a gap=80 }\n'
    doc = draw(source)

    assert doc.node("b").x - doc.node("a").right == pytest.approx(80)
    _, y, _, h = label_rect(doc.labels()["a->b"])
    [edge] = doc.edges()
    assert not y <= edge.points[0][1] <= y + h
    assert clear_of_boxes(doc, "a->b")


def test_the_label_of_an_arrow_past_a_box_stands_clear_of_it():
    source = (
        'system shop "Shop"\nsystem mid "Mid"\nsystem pay "Payments"\n'
        'shop -> pay "Charges cards through"\nview landscape\n'
    )
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)

    doc = parse_svg(result.svg)
    assert clear_of_boxes(doc, "shop->pay")
    assert len(tspan_lines(doc.labels()["shop->pay"])) == 1
    assert [w.message for w in result.warnings] == ["arrow shop -> pay crosses 'mid'"]


def test_the_label_of_an_arrow_past_a_placed_box_goes_where_there_is_room():
    source = (
        'system shop "Shop"\nsystem mid "Mid"\nsystem pay "Payments"\n'
        'shop -> pay "Charges cards through"\n'
        "view landscape { mid right-of shop gap=200  pay right-of mid gap=60 }\n"
    )
    result = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()).execute(source)

    doc = parse_svg(result.svg)
    x, _, w, _ = label_rect(doc.labels()["shop->pay"])
    assert doc.node("shop").right < x and x + w < doc.node("mid").x

import pytest

from tests.svgquery import parse_svg

MODEL = (
    'person buyer "Buyer"\n'
    'system shop "Shop" {\n'
    '  container web "Web"\n'
    '  container api "API" tech="Go" {\n'
    '    component orders "Orders" tech="Gin, SQL" desc="Takes orders."\n'
    '    component stock "Stock"\n'
    "  }\n"
    "}\n"
    'system bank "Bank"\n'
    'buyer -> web "Buys on"\n'
    'web -> orders "Orders via"\n'
    'orders -> stock "Checks"\n'
    'orders -> bank "Pays with"\n'
)


def _drawing(compile_diagram, source, key):
    result = compile_diagram.execute(source)
    assert result.errors == ()
    return parse_svg(result.drawing(key).svg)


@pytest.fixture
def doc(compile_diagram):
    return _drawing(compile_diagram, MODEL + "view components api\n", "components-api")


def _inside(inner, outer) -> bool:
    return (
        outer.x < inner.x
        and inner.right < outer.right
        and outer.y < inner.y
        and inner.bottom < outer.bottom
    )


def test_a_component_is_a_box_with_its_type_line(doc):
    orders = doc.node("orders")
    assert (orders.kind, orders.shape) == ("component", "component")
    assert orders.lines("name") == ["Orders"]
    assert orders.lines("meta") == ["[Component: Gin, SQL]"]
    assert orders.lines("desc") == ["Takes orders."]
    assert doc.node("stock").lines("meta") == ["[Component]"]


def _bars(box) -> list:
    return [r for r in box.el if r.tag.endswith("rect")][1:]


def test_a_component_has_the_uml_icon_across_its_left_edge(doc):
    orders = doc.node("orders")
    bars = _bars(orders)

    assert len(bars) == 2
    for bar in bars:
        x, w = float(bar.get("x")), float(bar.get("width"))
        assert x < orders.x < x + w


def test_the_icon_leaves_every_arrowhead_on_that_edge_in_sight(compile_diagram):
    sources = "".join(f'  container c{i} "C{i}"\n' for i in range(3))
    lines = "".join(f"  c{i} below c{i - 1} gap=64\n" for i in (1, 2))
    arrows = "".join(f'c{i} -> x "a{i}"\n' for i in range(3))
    doc = _drawing(
        compile_diagram,
        f'system s "S" {{\n{sources}  container api "API" {{ component x "X" desc="Does it." }}\n}}\n'
        f"{arrows}view components api {{\n{lines}  x right-of c1 gap=696\n"
        + "".join(f"  c{i} -> x from=right to=left\n" for i in range(3))
        + "}\n",
        "components-api",
    )

    ends = [e.points[-1][1] for e in doc.edges()]
    for bar in _bars(doc.node("x")):
        top = float(bar.get("y"))
        bottom = top + float(bar.get("height"))
        assert all(end + 5 <= top or bottom <= end - 5 for end in ends)


def test_the_container_boundary_is_inside_the_system_boundary(doc):
    shop, api = doc.boundary("shop"), doc.boundary("api")
    assert (shop.kind, api.kind) == ("system", "container")
    assert api.lines("meta") == ["[Container: Go]"]
    assert _inside(api, shop)
    assert _inside(doc.node("orders"), api) and _inside(doc.node("stock"), api)
    web = doc.node("web")
    assert _inside(web, shop) and (web.right < api.x or api.right < web.x)
    assert doc.node("bank").x > shop.right


def test_component_colors_come_from_their_theme_and_the_boundary_from_the_containers(
    compile_diagram,
):
    doc = _drawing(
        compile_diagram,
        "theme component color=#111111\ntheme container color=#222222\n"
        + MODEL
        + "view components api\n",
        "components-api",
    )

    def color(box):
        return next(r for r in box.el if r.tag.endswith("rect")).get("stroke")

    assert color(doc.node("orders")) == "#111111"
    assert color(doc.boundary("api")) == color(doc.node("web")) == "#222222"


def test_components_are_counted_in_the_summary(compile_diagram):
    summary = compile_diagram.execute(MODEL + "view components api\n").drawing("components-api").summary

    assert (summary.people, summary.systems, summary.containers) == (0, 2, 2)
    assert (summary.components, summary.relationships) == (2, 3)


def test_a_file_with_components_and_no_view_draws_every_level(compile_diagram):
    result = compile_diagram.execute(MODEL.replace('orders -> bank "Pays with"\n', ""))

    assert [d.key for d in result.drawings] == ["context-shop", "containers-shop", "components-api"]
    doc = parse_svg(result.drawing("containers-shop").svg)

    assert sorted(n.id for n in doc.nodes()) == ["api", "buyer", "web"]
    assert set(doc.labels()) == {"buyer->web", "web->api"}

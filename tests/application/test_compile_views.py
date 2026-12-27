import time

import pytest

from tests.svgquery import parse_svg

SHOP = (
    'person buyer "Buyer" desc="Buys things."\n'
    'person clerk "Clerk"\n'
    'system shop "Shop" desc="Sells things." {\n'
    '  container web "Web" tech="React"\n'
    '  container api "API" tech="Go"\n'
    "}\n"
    'system bank "Bank" desc="Moves money."\n'
    'system post "Post"\n'
    'system tax "Tax"\n'
    'buyer -> web "Buys on" tech="HTTPS"\n'
    'clerk -> web "Ships on"\n'
    'web -> api "Calls"\n'
    'api -> bank "Pays with"\n'
    'api -> post "Sends with"\n'
    'api -> tax "Reports to"\n'
)

GROUPED = SHOP.replace('system tax "Tax"\n', 'group "State" {\n  system tax "Tax"\n}\n')

BLUE, ORANGE, RED, PURPLE = "#2f62b8", "#b35900", "#b8152f", "#7a3e9d"


@pytest.fixture
def draw(compile_diagram):
    def draw(key: str, model: str = SHOP):
        result = compile_diagram.execute(model)
        assert result.errors == ()
        return parse_svg(result.drawing(key).svg)

    return draw


def color_of(box) -> str:
    [text] = [el for el in box.el if el.tag.endswith("text")][-1:]
    return text.get("fill")


def overlap(a, b) -> bool:
    return a.x < b.right and b.x < a.right and a.y < b.bottom and b.y < a.bottom


def test_a_context_view_draws_the_system_as_a_box_among_people_and_external_systems(draw):
    doc = draw("context-shop")

    assert {n.id: (n.kind, n.shape, n.lines("meta")) for n in doc.nodes()} == {
        "buyer": ("person", "person", ["[Person]"]),
        "clerk": ("person", "person", ["[Person]"]),
        "shop": ("system", "box", ["[Software System]"]),
        "bank": ("system", "box", ["[Software System]"]),
        "post": ("system", "box", ["[Software System]"]),
        "tax": ("system", "box", ["[Software System]"]),
    }
    assert doc.node("shop").lines("desc") == ["Sells things."]
    assert doc.boundaries() == []
    assert set(doc.labels()) == {
        "buyer->shop", "clerk->shop", "shop->bank", "shop->post", "shop->tax",
    }


def test_each_external_system_has_its_own_color(draw):
    doc = draw("context-shop")

    assert [color_of(doc.node(id)) for id in ("shop", "bank", "post", "tax")] == [
        BLUE, ORANGE, RED, PURPLE,
    ]


def test_an_inline_color_wins_and_the_seventh_external_system_starts_again(draw):
    systems = "".join(f'system e{i} "E{i}"\n' for i in range(7))
    arrows = "".join(f's -> e{i} "uses"\n' for i in range(7))
    model = f'system s "S"\n{systems}{arrows}'.replace('"E1"', '"E1" color=#123456')

    doc = draw("diagram", model)

    assert [color_of(doc.node(f"e{i}")) for i in range(7)] == [
        ORANGE, "#123456", PURPLE, "#0b7285", "#b0247a", "#7a5230", ORANGE,
    ]


def test_a_context_view_with_nothing_placed_has_people_left_and_the_rest_right(draw):
    doc = draw("context-shop")

    n, shop = doc.node, doc.node("shop")
    assert n("buyer").bottom < n("clerk").y
    assert max(n("buyer").right, n("clerk").right) + 230 == shop.x
    assert min(n(id).x for id in ("bank", "post", "tax")) == shop.right + 230


def test_placing_one_box_of_a_context_view_leaves_people_on_the_left(draw):
    doc = draw("context-shop", SHOP.replace('desc="Moves money."', "below shop"))

    n = doc.node
    assert n("bank").y == pytest.approx(n("shop").bottom + 100)
    assert max(n("buyer").right, n("clerk").right) < n("shop").x < n("post").x


def test_a_landscape_view_draws_every_system_as_an_internal_box(draw):
    together = SHOP.replace("system shop", 'group "All" {\nsystem shop').replace('"Tax"\n', '"Tax"\n}\n')

    doc = draw("landscape", together)

    assert sorted(n.id for n in doc.nodes()) == ["bank", "buyer", "clerk", "post", "shop", "tax"]
    assert {color_of(n) for n in doc.nodes() if n.kind == "system"} == {BLUE}
    assert doc.node("bank").lines("meta") == ["[Software System]"]


def test_an_external_system_has_the_same_color_in_every_view(draw):
    for key in ("context-shop", "containers-shop"):
        assert color_of(draw(key).node("post")) == RED


@pytest.mark.parametrize("view", ["landscape", "context shop", "containers shop"])
def test_a_view_with_nothing_placed_never_overlaps(draw, view):
    doc = draw(view.replace(" ", "-"), GROUPED)

    boxes = doc.nodes()
    assert not any(overlap(a, b) for a in boxes for b in boxes if a is not b)


def test_drawings_are_labelled_for_their_tabs_from_the_widest_to_the_closest(compile_diagram):
    result = compile_diagram.execute(GROUPED)

    assert [(d.key, d.label) for d in result.drawings] == [
        ("landscape", "Landscape"),
        ("context-shop", "Context"),
        ("containers-shop", "Containers"),
    ]


def test_two_drawings_that_would_share_a_label_add_the_name_of_their_scope(compile_diagram):
    result = compile_diagram.execute(
        SHOP.replace('desc="Moves money."', '{\n  container ledger "Ledger"\n}')
    )

    assert [d.label for d in result.drawings] == ["Context", "Containers - Shop", "Containers - Bank"]


def test_two_containers_of_the_same_name_are_told_apart_by_their_system(compile_diagram):
    result = compile_diagram.execute(
        'system a "A" { container a_api "API" { component x "X" } }\n'
        'system b "B" { container b_api "API" { component y "Y" } }\n'
        'container api "API" { component z "Z" }\n'
    )

    assert [d.label for d in result.drawings[-3:]] == ["API - A", "API - B", "API"]


def test_labels_that_the_name_of_the_system_cannot_tell_apart_use_the_id_of_the_scope(
    compile_diagram,
):
    result = compile_diagram.execute(
        'system s "S" {\n'
        '  container one "API" { component x "X" }\n'
        '  container two "API" { component y "Y" }\n'
        '  container ctx "Context" { component z "Z" }\n'
        "}\n"
        'container three "Web" { component v "V" }\n'
        'container four "Web" { component w "W" }\n'
    )

    assert [d.label for d in result.drawings] == [
        "Context - s", "Containers",
        "API - one", "API - two", "Context - ctx", "Web - three", "Web - four",
    ]


def test_a_large_model_with_as_many_drawings_as_a_file_can_have_compiles_quickly(compile_diagram):
    systems = range(25)
    containers = [(s, c) for s in systems for c in range(10)]
    source = 'person p "P"\n'
    for s in systems:
        inside = "".join(
            f'container c{s}_{c} "C" {{ component a{s}_{c} "A" component b{s}_{c} "B" }}\n'
            for c in range(10)
        )
        source += f'system s{s} "S{s}" {{\n{inside}}}\n'
    for s, c in containers:
        source += f'a{s}_{c} -> b{s}_{(c + 1) % 10} "calls"\n'
        source += f'b{s}_{c} -> a{(s + 1) % 25}_{c} "asks"\n'
        source += f'p -> c{s}_{c} "uses"\n'

    start = time.perf_counter()
    result = compile_diagram.execute(source)

    assert result.errors == ()
    assert len(result.drawings) == 50
    assert time.perf_counter() - start < 5


def test_a_drawing_in_which_every_pair_of_systems_is_joined_compiles_quickly(compile_diagram):
    systems = range(60)
    source = "".join(f'system s{s} "S{s}"\n' for s in systems)
    source += "".join(f's{a} -> s{b} "calls"\n' for a in systems for b in range(a + 1, 60))

    start = time.perf_counter()
    result = compile_diagram.execute(source)

    assert [d.summary.relationships for d in result.drawings] == [1770]
    assert time.perf_counter() - start < 5

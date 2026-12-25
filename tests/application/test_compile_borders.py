"""An arrow crosses the border of a system or a group, but never runs along it."""

import pytest

from tests.svgquery import drawn

BESIDE = 8


@pytest.fixture
def draw(compile_diagram):
    def draw(source):
        result = compile_diagram.execute(source)
        assert result.errors == ()
        return drawn(result, source)

    return draw


def along_borders(doc):
    found = []
    for edge in doc.edges():
        for (x1, y1), (x2, y2) in zip(edge.points, edge.points[1:]):
            for box in doc.boundaries():
                if y1 == y2:
                    near = min(abs(y1 - box.y), abs(y1 - box.bottom)) < BESIDE
                    shared = min(max(x1, x2), box.right) - max(min(x1, x2), box.x)
                else:
                    near = min(abs(x1 - box.x), abs(x1 - box.right)) < BESIDE
                    shared = min(max(y1, y2), box.bottom) - max(min(y1, y2), box.y)
                if near and shared > 1:
                    found.append((edge.source, edge.target, box.id))
    return found


def test_an_arrow_takes_another_way_rather_than_run_along_a_group(draw):
    doc = draw(
        'person customer "Customer"\n'
        'group "Shoes" {\n  system shop "Shop"\n  system warehouse "Warehouse"\n}\n'
        'group "Parcels" {\n  system courier "Tracking"\n  person driver "Driver"\n}\n'
        'system stripe "Stripe"\n'
        'customer -> shop "Orders"\nshop -> warehouse "Sends to"\nshop -> stripe "Charges with"\n'
        'warehouse -> courier "Books with"\ndriver -> courier "Plans with"\n'
        "view landscape {\n"
        "  shop below customer gap=300\n  warehouse below shop gap=130\n"
        "  courier right-of warehouse gap=420\n  driver right-of courier gap=200\n"
        "  stripe right-of shop gap=420  align-middle customer\n}\n"
    )

    assert along_borders(doc) == []


@pytest.mark.parametrize("offset", range(0, 60, 6))
def test_a_straight_arrow_moves_off_a_border_it_would_run_along(draw, offset):
    # The top of the group passes behind the arrow, at a different height each time. z only
    # sets that height.
    doc = draw(
        'system z "Z"\nsystem a "A"\nsystem b "B"\ngroup "G" {\n  system c "C"\n}\na -> b "calls"\n'
        "view landscape {\n"
        f"  z above a gap=300\n  b right-of a gap=696\n  c right-of a gap=196 below z gap={410 - offset}\n}}\n"
    )

    assert along_borders(doc) == []


@pytest.mark.parametrize("sides", ["from=right to=left", "from=right to=top", "from=bottom to=left"])
@pytest.mark.parametrize("top", range(100, 330, 23))
def test_an_arrow_with_its_sides_set_moves_off_a_border(draw, sides, top):
    doc = draw(
        'system z "Z"\nsystem a "A"\nsystem b "B"\ngroup "G" {\n  system c "C"\n}\na -> b "calls"\n'
        f"view landscape {{\n  z above a gap=300\n  b right-of a gap=696 below a gap=264\n  c right-of a gap=126 below z gap={300 + top}\n  a -> b {sides}\n}}\n"
    )

    assert along_borders(doc) == []

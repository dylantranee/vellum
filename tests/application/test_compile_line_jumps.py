"""An arrow that has to cross another hops over it."""

import re

import pytest

from tests.svgquery import label_rect, parse_svg

SHOP = (
    'person customer "Customer"\n'
    'system shop "Online shop" {\n'
    '  container web "Web shop"\n  container orders "Orders"\n'
    '  container search "Search" below web\n  container db "Database" below orders\n'
    '}\nsystem stripe "Stripe"\n'
    'customer -> web "Buys in"\nweb -> orders "Places orders with"\n'
)
CROSSING = SHOP + (
    'orders -> db "Saves orders in"\nweb -> db "Reads carts from"\n'
    'web -> stripe "Shows the card form of"\ncustomer -> orders "Tracks parcels in"\n'
)


@pytest.fixture
def draw(compile_diagram):
    def draw(text):
        result = compile_diagram.execute(text)
        assert (result.errors, result.warnings) == ((), ())
        return parse_svg(result.drawing("containers-shop").svg)

    return draw


def crossings(doc):
    """The key of the level arrow and where the upright one meets it."""
    parts = [(e, p, q) for e in doc.edges() for p, q in zip(e.points, e.points[1:])]
    return [
        (f"{one.source}->{one.target}", x, y)
        for one, (x1, y), (x2, y2) in parts
        for other, (x, y3), (x4, y4) in parts
        if one is not other and y == y2 and x == x4
        and min(x1, x2) < x < max(x1, x2) and min(y3, y4) < y < max(y3, y4)
    ]


def test_the_level_arrow_hops_over_the_upright_one(draw):
    doc = draw(CROSSING)

    [(level, x, y)] = crossings(doc)
    [(key, (left, right, height))] = doc.jumps()
    assert key == level
    assert (left, right, height) == pytest.approx((x - 6, x + 6, y), abs=0.02)


def test_the_line_stops_where_its_jump_is(draw):
    doc = draw(CROSSING)

    [(key, _)] = doc.jumps()
    assert {f"{e.source}->{e.target}" for e in doc.edges() if e.d.count("M") == 2} == {key}


def test_a_label_leaves_the_jump_in_sight(draw):
    doc = draw(
        SHOP.replace('system stripe "Stripe"', 'system mail "Mailgun"')
        + 'search -> db "Reads shoes from"\norders -> db "Saves orders in"\n'
        'orders -> mail "Sends receipts with"\nweb -> db "Reads carts from"\n'
        'search -> mail "Reports failures to"\n'
    )

    assert doc.jumps()
    for _, (left, right, y) in doc.jumps():
        for label in doc.labels().values():
            lx, ly, w, h = label_rect(label)
            assert lx >= right or lx + w <= left or ly >= y or ly + h <= y - 6


def test_arrows_that_do_not_cross_have_no_jump(draw):
    assert draw(SHOP).jumps() == []


def test_a_bend_beside_a_jump_leaves_it_room(draw):
    doc = draw(
        SHOP.replace('system stripe "Stripe"\n', "")
        + 'web -> db "Reads carts from"\norders -> search "Updates stock in"\n'
    )

    [(key, (left, right, _))] = doc.jumps()
    [arrow] = [e for e in doc.edges() if f"{e.source}->{e.target}" == key]
    corner = min((x for x, _ in arrow.points[1:-1]), key=lambda x: abs(x - left))
    starts = [float(x) for x in re.findall(r"L ([-\d.]+) [-\d.]+ Q", arrow.d)]
    assert not left < corner < right
    assert all(not left < x < right for x in starts)

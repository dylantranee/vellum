"""An arrow with a box in its way goes around it."""

import pytest

from tests.svgquery import label_rect, parse_svg
from vellum.domain.layout.metrics import person_body_top

HUB = (
    'person p "P"\nsystem s "S" {\n  container web "Web"\n  container api "API"\n'
    '  container db "DB"\n  container jobs "Jobs" below web\n  container sync "Sync" below api\n}\n'
    'system x "X"\np -> web "Uses"\nweb -> api "Calls"\napi -> db "Reads"\n'
    'sync -> x "Fetches from"\n'
)


@pytest.fixture
def draw(compile_diagram):
    def draw(text, key=None):
        result = compile_diagram.execute(text)
        assert (result.errors, result.warnings) == ((), ())
        return parse_svg((result.drawing(key) if key else result.drawings[-1]).svg)

    return draw


def edge(doc, source, target):
    [found] = [e for e in doc.edges() if (e.source, e.target) == (source, target)]
    return found


def clear(doc, arrow, by=0):
    return all(
        max(x1, x2) <= n.x - by
        or min(x1, x2) >= n.right + by
        or max(y1, y2) <= n.y - by
        or min(y1, y2) >= n.bottom + by
        for (x1, y1), (x2, y2) in zip(arrow.points, arrow.points[1:])
        for n in doc.nodes()
        if n.id not in (arrow.source, arrow.target)
    )


def test_an_arrow_to_an_external_system_goes_past_the_box_beside_it(draw):
    doc = draw(HUB + 'api -> x "Looks up"\n', "containers-s")

    assert clear(doc, edge(doc, "api", "x"), by=11.9)


def test_it_stays_inside_the_system_both_ends_are_in(draw):
    doc = draw(HUB + 'web -> db "Reads too"\n', "containers-s")

    frame, arrow = doc.boundary("s"), edge(doc, "web", "db")
    assert clear(doc, arrow)
    assert all(frame.x < x < frame.x + frame.w and frame.y < y < frame.y + frame.h for x, y in arrow.points)


def test_two_that_go_the_same_way_do_not_share_a_line(draw):
    doc = draw(
        'group "G" {\n  system a "A"\n  system b "B"\n  system c "C"\n  system d "D"\n'
        "  b right-of a\n  c right-of b\n  d right-of c\n}\n"
        'a -> c "Asks"\nb -> d "Asks"\n',
        "landscape",
    )

    one, other = edge(doc, "a", "c"), edge(doc, "b", "d")
    assert clear(doc, one) and clear(doc, other)
    levels = [
        {round(y1) for (x1, y1), (x2, y2) in zip(e.points, e.points[1:]) if y1 == y2 and abs(x2 - x1) > 200}
        for e in (one, other)
    ]
    assert not levels[0] & levels[1]


def test_what_goes_around_the_outside_stays_on_the_page(draw):
    doc = draw('person a "A"\nperson b "B" right-of a\nperson c "C" right-of b\na -> c "Asks about everything"\n')

    arrow = edge(doc, "a", "c")
    assert clear(doc, arrow)
    x, y, w, h = label_rect(doc.labels()["a->c"])
    assert min(x, y) >= 10
    assert all(px >= 10 and py >= 10 for px, py in arrow.points)


def test_chosen_sides_are_kept(compile_diagram):
    result = compile_diagram.execute(HUB + 'api -> x "Looks up" from=right to=left\n')

    assert "arrow api -> x crosses 'db'" in result.warnings[0].message


def test_it_meets_a_person_at_the_body(draw):
    doc = draw(HUB + 'p -> db "Reads"\n', "containers-s")

    person, arrow = doc.node("p"), edge(doc, "p", "db")
    assert clear(doc, arrow)
    x, y = arrow.points[0]
    top = person.y + person_body_top(person.w)
    assert top <= y <= person.bottom or person.x < x < person.right


def test_it_goes_past_the_name_of_a_container(draw):
    doc = draw(
        'system s "S" {\n  container web "Web"\n  container db "DB"\n  container api "API" {\n'
        '    component auth "Auth"\n    component lib "Lib"\n  }\n}\n'
        'web -> auth "Signs in"\nweb -> lib "Updates"\nlib -> db "Reads"\n',
        "components-api",
    )

    frame = doc.boundary("api")
    name = (frame.x + 20, frame.y + frame.h - 60, frame.x + 100, frame.y + frame.h - 20)
    for arrow in doc.edges():
        assert clear(doc, arrow)
        for (x1, y1), (x2, y2) in zip(arrow.points, arrow.points[1:]):
            left, top, right, bottom = name
            assert max(x1, x2) <= left or min(x1, x2) >= right or max(y1, y2) <= top or min(y1, y2) >= bottom


def test_it_takes_one_more_bend_rather_than_cross_another_arrow(draw):
    doc = draw(
        'person customer "Customer"\n'
        'group "Shoe company" {\n'
        '  person agent "Support agent"\n'
        '  system shop "Online shop"\n'
        '  system desk "Support desk" below agent\n'
        "}\n"
        'customer -> shop "Orders shoes using"\n'
        'agent -> desk "Answers questions in"\n',
        "landscape",
    )

    arrow, agent = edge(doc, "customer", "shop"), doc.node("agent")
    assert clear(doc, arrow)
    beside = [y for (x1, y), (x2, _) in zip(arrow.points, arrow.points[1:]) if x1 < agent.x and x2 > agent.right]
    assert beside and max(beside) < agent.y


SQUARE = (
    'person customer "Customer"\nsystem shop "Online shop" {\n'
    '  container web "Web shop"\n  container orders "Orders"\n'
    '  container stock "Stock" below web\n  container db "Database" below orders\n}\n'
    'system mail "Mailgun"\ncustomer -> web "Buys in"\nweb -> orders "Places orders with"\n'
)


def parts(arrow):
    return zip(arrow.points, arrow.points[1:])


def test_two_diagonal_arrows_do_not_look_like_one_line(draw):
    doc = draw(
        SQUARE + 'web -> db "Reads carts from"\norders -> stock "Reserves pairs in"\n', "containers-shop"
    )

    one, other = edge(doc, "web", "db"), edge(doc, "orders", "stock")
    assert clear(doc, one) and clear(doc, other)
    for (x1, y1), (x2, y2) in parts(one):
        for (x3, y3), (x4, y4) in parts(other):
            if x1 == x2 and x3 == x4 and min(max(y1, y2), max(y3, y4)) - max(min(y1, y2), min(y3, y4)) > 6:
                assert abs(x1 - x3) >= 6
            if y1 == y2 and y3 == y4 and min(max(x1, x2), max(x3, x4)) - max(min(x1, x2), min(x3, x4)) > 6:
                assert abs(y1 - y3) >= 6


@pytest.mark.parametrize(
    "arrows",
    [
        'orders -> db "Saves in"\norders -> mail "Sends with"\ndb -> mail "Exports to"\nstock -> mail "Reports to"\n',
        'orders -> mail "Sends with"\nstock -> mail "Reports to"\n',
    ],
)
def test_no_arrow_runs_along_the_side_of_a_box(draw, arrows):
    doc = draw(SQUARE + arrows, "containers-shop")

    assert all(clear(doc, arrow, by=5) for arrow in doc.edges())


def test_it_enters_the_top_of_a_box_when_that_saves_a_bend(draw):
    doc = draw(
        'person customer "Customer"\n'
        'group "Shoe company" {\n'
        '  person agent "Support agent"\n'
        '  system shop "Online shop"\n'
        '  system desk "Support desk" below agent\n'
        "}\n"
        'customer -> shop "Orders shoes using"\n'
        'agent -> desk "Answers questions in"\n'
        'desk -> shop "Looks up orders in"\n',
        "landscape",
    )

    arrow, shop = edge(doc, "customer", "shop"), doc.node("shop")
    assert arrow.bends == 2
    assert arrow.points[-1] == pytest.approx((shop.x + shop.w / 2, shop.y))

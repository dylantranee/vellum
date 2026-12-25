from itertools import permutations

import pytest

from vellum.domain.layout.errors import BoundariesOverlap, BoundaryOverlap
from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.placement import PlacementSolver
from vellum.domain.layout.problem import (
    Direction,
    DirectionalConstraint,
    LayoutBoundary,
    LayoutNode,
    LayoutProblem,
    TextBlock,
)

LABEL = TextBlock((), Size(60, 10))  # an empty boundary with it is 100 x 50


def node(id, x=None, y=None):
    return LayoutNode(id=id, kind="container", size=Size(100, 50), x=x, y=y)


def right_of(target, gap):
    return DirectionalConstraint(Direction.RIGHT_OF, target, gap)


def below(target, gap):
    return DirectionalConstraint(Direction.BELOW, target, gap)


def shop(*members):
    return LayoutBoundary("shop", members=members, text=LABEL)


def api(*members):
    return LayoutBoundary("api", members=members, parent="shop", kind="container", text=LABEL)


def solve(nodes, boundaries=()):
    return PlacementSolver().solve(LayoutProblem(tuple(nodes), tuple(boundaries), grouped=True))


def test_the_row_keeps_members_together_and_leaves_80px_more_per_boundary_line_crossed():
    placed = solve(
        [node("a"), node("reader"), node("web"), node("b")], [shop("web"), api("a", "b")]
    )

    assert {id: rect.x for id, rect in placed.nodes.items()} == {
        "a": 0,
        "b": 280,  # no line crossed: the 180px between any two boxes of the row
        "web": 640,  # out of api: 80 more
        "reader": 1000,  # out of shop: 80 more
    }
    assert {rect.y for rect in placed.nodes.values()} == {0}


def test_the_row_counts_every_line_between_two_systems():
    crm = LayoutBoundary("crm", members=("c",))

    placed = solve([node("a"), node("c")], [shop(), api("a"), crm])

    # Out of api and shop, into crm: 180 and three times 80.
    assert placed.nodes["c"].x == 520


@pytest.mark.parametrize("order", list(permutations(["a", "b", "web", "reader", "c"])))
def test_a_row_in_any_order_has_no_overlap(order):
    crm = LayoutBoundary("crm", members=("c",))
    jobs = LayoutBoundary("jobs", members=(), parent="shop", kind="container", text=LABEL)

    solve([node(id) for id in order], [shop("web"), crm, api("a", "b"), jobs])


def test_unplaced_boxes_that_nothing_is_placed_against_go_below_everything_placed():
    placed = solve(
        [node("new"), node("reader"), node("web", x=right_of("reader", 200)), node("newer")],
        [shop("web")],
    )

    assert placed.nodes["reader"] == Rect(0, 0, 100, 50)
    # shop ends at 50 + 80, and the row starts 80 below it.
    assert placed.nodes["new"] == Rect(0, 210, 100, 50)
    assert placed.nodes["newer"] == Rect(280, 210, 100, 50)


def test_a_new_member_goes_below_the_placed_boxes_inside_its_own_boundary():
    placed = solve(
        [
            node("reader"),
            node("a", x=right_of("reader", 300)),
            node("new"),
            node("web"),
            node("admin"),
        ],
        [shop("web"), api("a", "new")],
    )

    assert placed.nodes["new"] == Rect(400, 130, 100, 50)
    # api now ends at 180 + 80, and shop's own new box goes below that.
    assert placed.boundaries["api"].bottom == 260
    assert placed.nodes["web"] == Rect(320, 340, 100, 50)
    assert placed.boundaries["shop"].bottom == 470
    assert placed.nodes["admin"] == Rect(0, 550, 100, 50)


def test_a_new_boundary_below_the_placed_boxes_clears_them_with_its_own_padding():
    placed = solve([node("a"), node("b", x=right_of("a", 80)), node("c")], [shop(), api("c")])

    assert placed.nodes["c"].y == 50 + 80 + 2 * 80
    assert placed.boundaries["shop"].top == 130


def test_an_empty_nested_boundary_goes_below_the_placed_boxes_of_its_parent():
    placed = solve(
        [node("reader"), node("web", x=right_of("reader", 200))], [shop("web"), api()]
    )

    assert placed.boundaries["api"] == Rect(300, 130, 100, 50)
    assert placed.boundaries["shop"] == Rect(220, -80, 260, 340)


def test_a_new_boundary_does_not_widen_the_one_around_it_to_the_left():
    placed = solve(
        [node("web"), node("cart", x=right_of("web", 80)), node("c")],
        [shop("web", "cart"), api("c")],
    )

    assert placed.boundaries["shop"].left == -80


def test_a_new_member_that_grows_its_boundary_onto_a_placed_box_is_named():
    with pytest.raises(BoundaryOverlap) as caught:
        solve(
            [node("a"), node("web", y=below("a", 100)), node("new")],
            [shop("web"), api("a", "new")],
        )

    assert (caught.value.node, caught.value.boundary, caught.value.at) == ("web", "api", "new")
    assert str(caught.value) == "'web' overlaps container 'api', which grew to hold 'new'"


def test_a_box_placed_onto_a_boundary_is_blamed_even_when_a_new_member_grew_it():
    with pytest.raises(BoundaryOverlap) as caught:
        solve(
            [node("a"), node("web", y=below("a", 10)), node("new")],
            [shop("web"), api("a", "new")],
        )

    assert (caught.value.node, caught.value.at) == ("web", "web")


def test_a_new_member_that_grows_its_boundary_onto_another_boundary_is_blamed():
    crm = LayoutBoundary("crm", members=("c",))

    with pytest.raises(BoundariesOverlap) as caught:
        solve(
            [node("a"), node("c", x=right_of("a", 150), y=below("a", 250)), node("new")],
            [LayoutBoundary("shop", members=("a", "new")), crm],
        )

    assert (caught.value.boundary, caught.value.other, caught.value.at) == ("crm", "shop", "new")

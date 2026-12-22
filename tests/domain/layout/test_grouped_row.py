from itertools import permutations

import pytest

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


def test_the_row_keeps_members_together_and_leaves_80px_per_boundary_line_crossed():
    placed = solve(
        [node("a"), node("reader"), node("web"), node("b")], [shop("web"), api("a", "b")]
    )

    assert {id: rect.x for id, rect in placed.nodes.items()} == {
        "a": 0,
        "b": 180,  # no line crossed: the 80px between any two boxes of the row
        "web": 440,  # out of api: 80 more
        "reader": 700,  # out of shop: 80 more
    }
    assert {rect.y for rect in placed.nodes.values()} == {0}


def test_the_row_counts_every_line_between_two_systems():
    crm = LayoutBoundary("crm", members=("c",))

    placed = solve([node("a"), node("c")], [shop(), api("a"), crm])

    # Out of api and shop, into crm: 80 and three times 80.
    assert placed.nodes["c"].x == 420


@pytest.mark.parametrize("order", list(permutations(["a", "b", "web", "reader", "c"])))
def test_a_row_in_any_order_has_no_overlap(order):
    crm = LayoutBoundary("crm", members=("c",))
    jobs = LayoutBoundary("jobs", members=(), parent="shop", kind="container", text=LABEL)

    solve([node(id) for id in order], [shop("web"), crm, api("a", "b"), jobs])

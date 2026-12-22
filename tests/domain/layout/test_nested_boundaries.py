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


def node(id, x=None, y=None):
    return LayoutNode(id=id, kind="container", size=Size(100, 50), x=x, y=y)


def right_of(target, gap):
    return DirectionalConstraint(Direction.RIGHT_OF, target, gap)


def below(target, gap):
    return DirectionalConstraint(Direction.BELOW, target, gap)


def shop(*members, **kwargs):
    return LayoutBoundary("shop", members=members, **kwargs)


def api(*members, **kwargs):
    return LayoutBoundary("api", members=members, parent="shop", kind="container", **kwargs)


def solve(nodes, boundaries):
    return PlacementSolver().solve(LayoutProblem(tuple(nodes), tuple(boundaries)))


@pytest.mark.parametrize("nested_first", [False, True])
def test_a_nested_boundary_is_enclosed_before_the_one_around_it(nested_first):
    # web's right edge is 80px past api's own edge, inside shop only.
    boundaries = [shop("web"), api("a")]
    placed = solve(
        [node("a"), node("web", x=right_of("a", 160))],
        reversed(boundaries) if nested_first else boundaries,
    )

    assert placed.boundaries["api"] == Rect(-80, -80, 260, 210)
    # x: from 80 left of api to 80 right of web (260..360).
    assert placed.boundaries["shop"] == Rect(-160, -160, 600, 370)


def test_a_boundary_holding_only_a_nested_one_encloses_it():
    placed = solve([node("a")], [shop(), api("a")])

    assert placed.boundaries["shop"] == Rect(-160, -160, 420, 370)


def test_an_empty_nested_boundary_is_laid_out_inside_its_parent():
    placed = solve([], [shop(), api(text=TextBlock((), Size(90, 43)))])

    assert placed.boundaries["api"] == Rect(0, 0, 130, 83)
    assert placed.boundaries["shop"] == Rect(-80, -80, 290, 243)


def test_a_box_of_the_parent_inside_the_nested_boundary_is_an_overlap():
    with pytest.raises(BoundaryOverlap) as caught:
        solve([node("a"), node("web", x=right_of("a", 79))], [shop("web"), api("a")])

    assert (caught.value.node, caught.value.boundary, caught.value.at) == ("web", "api", "web")
    assert str(caught.value) == "'web' overlaps container 'api'"


def test_two_nested_boundaries_side_by_side_are_compared():
    jobs = LayoutBoundary("jobs", members=("j",), parent="shop", kind="container")

    with pytest.raises(BoundariesOverlap) as caught:
        solve([node("a"), node("j", x=right_of("a", 159))], [shop(), api("a"), jobs])

    assert (caught.value.boundary, caught.value.other, caught.value.at) == ("jobs", "api", "j")


def test_an_overlap_pads_the_blamed_member_once_per_boundary_around_it():
    # a is 159px below reader: only with both boundaries' padding does it reach it.
    with pytest.raises(BoundaryOverlap) as caught:
        solve([node("reader"), node("a", y=below("reader", 159))], [shop(), api("a")])

    assert (caught.value.node, caught.value.boundary, caught.value.at) == ("reader", "shop", "a")


def test_two_boundaries_that_overlap_blame_the_nested_member_that_moved():
    crm = LayoutBoundary("crm", members=("c",))

    with pytest.raises(BoundariesOverlap) as caught:
        solve([node("c"), node("a", x=right_of("c", 239))], [crm, shop(), api("a")])

    assert (caught.value.boundary, caught.value.other, caught.value.at) == ("shop", "crm", "a")

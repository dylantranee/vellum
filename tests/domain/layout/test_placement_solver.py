import pytest

from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.placement import PlacementSolver
from vellum.domain.layout.problem import (
    AlignedConstraint,
    Alignment,
    Direction,
    DirectionalConstraint,
    LayoutNode,
    LayoutProblem,
)


def node(id, w, h, x=None, y=None):
    return LayoutNode(id=id, kind="container", size=Size(w, h), x=x, y=y)


def solve(*nodes):
    return PlacementSolver().solve(LayoutProblem(nodes=nodes)).nodes


def test_unconstrained_nodes_flow_left_to_right_with_a_root_gap():
    placed = solve(node("a", 100, 50), node("b", 60, 40))

    assert placed["a"] == Rect(0, 0, 100, 50)
    # a ends at x=100; the root gap is 80, so b starts at 180, top-aligned.
    assert placed["b"] == Rect(180, 0, 60, 40)


# Anchor a is the root at (0, 0), 100 x 50. Node b is 60 x 40 and sits
# 20px below a (so its y is 70) while one alignment fixes its x, or
# 20px right of a (so its x is 120) while one alignment fixes its y.
@pytest.mark.parametrize(
    ("alignment", "expected"),
    [
        (Alignment.LEFT, Rect(0, 70, 60, 40)),
        (Alignment.RIGHT, Rect(40, 70, 60, 40)),  # 100 - 60
        (Alignment.CENTER, Rect(20, 70, 60, 40)),  # 50 - 30
        (Alignment.TOP, Rect(120, 0, 60, 40)),
        (Alignment.BOTTOM, Rect(120, 10, 60, 40)),  # 50 - 40
        (Alignment.MIDDLE, Rect(120, 5, 60, 40)),  # 25 - 20
    ],
)
def test_alignment_fixes_one_axis_against_the_target(alignment, expected):
    aligned = AlignedConstraint(alignment, "a")
    if alignment in (Alignment.LEFT, Alignment.RIGHT, Alignment.CENTER):
        b = node("b", 60, 40, x=aligned, y=DirectionalConstraint(Direction.BELOW, "a", 20))
    else:
        b = node("b", 60, 40, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 20), y=aligned)

    placed = solve(node("a", 100, 50), b)

    assert placed["b"] == expected


def test_boundary_is_the_members_bounding_box_plus_80px_padding():
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            node("b", 60, 40, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 20)),
        ),
        boundaries=(LayoutBoundary("s", members=("a", "b")),),
    )

    boundaries = PlacementSolver().solve(problem).boundaries

    # Members span x 0..180 (b: 120..180) and y 0..50; pad 80 on every side.
    assert boundaries["s"] == Rect(-80, -80, 340, 210)


def test_a_non_member_inside_the_padding_is_a_boundary_overlap():
    from vellum.domain.layout.errors import BoundaryOverlap
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            # 79px right of a: inside the 80px padding by one pixel.
            node("p", 60, 40, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 79)),
        ),
        boundaries=(LayoutBoundary("s", members=("a",)),),
    )

    with pytest.raises(BoundaryOverlap) as caught:
        PlacementSolver().solve(problem)

    assert (caught.value.node, caught.value.boundary) == ("p", "s")


def test_a_non_member_just_outside_the_padding_is_fine():
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            node("p", 60, 40, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 80)),
        ),
        boundaries=(LayoutBoundary("s", members=("a",)),),
    )

    placed = PlacementSolver().solve(problem)

    assert placed.nodes["p"].x == 180


def test_two_overlapping_boundaries_are_reported_at_the_member_that_moved():
    from vellum.domain.layout.errors import BoundariesOverlap
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            # s1 spans x -80..180; b at 200 makes s2 span 120..380.
            node("b", 100, 50, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 100)),
        ),
        boundaries=(
            LayoutBoundary("s1", members=("a",)),
            LayoutBoundary("s2", members=("b",)),
        ),
    )

    with pytest.raises(BoundariesOverlap) as caught:
        PlacementSolver().solve(problem)

    assert (caught.value.boundary, caught.value.other) == ("s2", "s1")
    assert caught.value.at == "b"


def test_overlap_errors_use_each_boundarys_own_word():
    from vellum.domain.layout.errors import BoundariesOverlap, BoundaryOverlap
    from vellum.domain.layout.problem import LayoutBoundary

    a = node("a", 100, 50)
    near = node("b", 100, 50, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 10))
    # 100px clears api's own padding, not both boundaries'.
    clear = node("b", 100, 50, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 100))
    api = LayoutBoundary("api", members=("a",), kind="container")

    with pytest.raises(BoundaryOverlap) as onto_node:
        PlacementSolver().solve(LayoutProblem((a, near), (api,)))
    with pytest.raises(BoundariesOverlap) as onto_boundary:
        PlacementSolver().solve(LayoutProblem((a, clear), (api, LayoutBoundary("shop", members=("b",)))))

    assert str(onto_node.value) == "'b' overlaps container 'api'"
    assert str(onto_boundary.value) == "system 'shop' overlaps container 'api'"


def test_a_non_member_placed_into_a_boundary_is_blamed_on_itself():
    from vellum.domain.layout.errors import BoundaryOverlap
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            node("p", 60, 40, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 10)),
        ),
        boundaries=(LayoutBoundary("s", members=("a",)),),
    )

    with pytest.raises(BoundaryOverlap) as caught:
        PlacementSolver().solve(problem)

    assert caught.value.at == "p"


def test_a_boundary_that_grows_onto_an_unplaced_node_is_blamed_on_the_member_placed_there():
    from vellum.domain.layout.errors import BoundaryOverlap
    from vellum.domain.layout.problem import LayoutBoundary

    problem = LayoutProblem(
        nodes=(
            node("p", 60, 40),
            node("a", 100, 50, y=DirectionalConstraint(Direction.BELOW, "p", 10)),
        ),
        boundaries=(LayoutBoundary("s", members=("a",)),),
    )

    with pytest.raises(BoundaryOverlap) as caught:
        PlacementSolver().solve(problem)

    assert (caught.value.node, caught.value.boundary) == ("p", "s")
    assert caught.value.at == "a"


def test_a_system_with_no_members_fits_its_label_and_joins_the_row():
    from vellum.domain.layout.geometry import Size
    from vellum.domain.layout.problem import LayoutBoundary, TextBlock

    label = TextBlock((), Size(90, 43))
    problem = LayoutProblem(
        nodes=(node("a", 100, 50),),
        boundaries=(LayoutBoundary("s", members=(), text=label),),
    )

    boundaries = PlacementSolver().solve(problem).boundaries

    # The label is inset 20px on every side: 130 x 83. It follows a (0..100)
    # after the 80px root gap.
    assert boundaries["s"] == Rect(180, 0, 130, 83)


def test_a_node_placed_onto_a_system_with_no_members_is_a_boundary_overlap():
    from vellum.domain.layout.errors import BoundaryOverlap
    from vellum.domain.layout.geometry import Size
    from vellum.domain.layout.problem import LayoutBoundary, TextBlock

    problem = LayoutProblem(
        nodes=(
            node("a", 100, 50),
            node("p", 100, 50, x=DirectionalConstraint(Direction.RIGHT_OF, "a", 100)),
        ),
        boundaries=(LayoutBoundary("s", members=(), text=TextBlock((), Size(90, 43))),),
    )

    with pytest.raises(BoundaryOverlap) as caught:
        PlacementSolver().solve(problem)

    assert (caught.value.node, caught.value.boundary, caught.value.at) == ("p", "s", "p")


def test_a_long_chain_declared_back_to_front_is_solved():
    n = 5000
    chain = [
        node(f"n{i}", 10, 10, x=DirectionalConstraint(Direction.RIGHT_OF, f"n{i + 1}", 0))
        for i in range(n - 1)
    ]

    placed = solve(*chain, node(f"n{n - 1}", 10, 10))

    assert placed["n0"] == Rect((n - 1) * 10, 0, 10, 10)

import pytest

from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.placement import PlacementSolver
from vellum.domain.layout.problem import (
    Direction,
    DirectionalConstraint,
    LayoutNode,
    LayoutProblem,
)


def node(id, column, w=100, h=50, x=None, y=None):
    return LayoutNode(id=id, kind="system", size=Size(w, h), x=x, y=y, column=column)


def solve(*nodes):
    return PlacementSolver().solve(LayoutProblem(nodes, grouped=True)).nodes


def test_columns_are_230px_apart_and_centred_on_the_scope():
    placed = solve(
        node("reader", 0, w=180, h=200),
        node("shop", 1),
        node("mail", 2),
        node("admin", 0, w=200, h=200),
        node("bank", 2, w=140),
    )

    # The people are 200 + 80 + 200 high, so their middle is 240 below their top.
    assert placed == {
        "reader": Rect(10, -240, 180, 200),  # centred in a column 200 wide
        "admin": Rect(0, 40, 200, 200),
        "shop": Rect(430, -25, 100, 50),
        "mail": Rect(780, -90, 100, 50),  # centred in a column 140 wide
        "bank": Rect(760, 40, 140, 50),
    }


def test_a_column_with_no_boxes_takes_no_space():
    placed = solve(node("shop", 1), node("mail", 2))

    assert (placed["shop"].x, placed["mail"].x) == (0, 330)


@pytest.mark.parametrize("people", [1, 2, 5])
def test_people_are_left_of_the_scope_and_never_overlap(people):
    placed = solve(
        node("shop", 1), *(node(f"p{i}", 0, w=180, h=180) for i in range(people)), node("mail", 2)
    )

    assert all(placed[f"p{i}"].right + 230 == placed["shop"].left for i in range(people))
    tops = [placed[f"p{i}"].top for i in range(people)]
    assert tops == sorted(tops)


def test_boxes_placed_against_a_box_leave_it_in_its_column():
    placed = solve(
        node("reader", 0),
        node("shop", 1, x=DirectionalConstraint(Direction.RIGHT_OF, "reader", 300)),
        node("mail", 2, x=DirectionalConstraint(Direction.RIGHT_OF, "shop", 50)),
    )

    assert placed["reader"] == Rect(0, -25, 100, 50)
    assert placed["shop"].x == 400
    assert placed["mail"].x == 550

import pytest

from vellum.domain.layout.geometry import Rect, Size
from vellum.domain.layout.metrics import person_body_top, person_height
from vellum.domain.layout.placement import PlacementSolver
from vellum.domain.layout.problem import (
    AbsoluteConstraint,
    AlignedConstraint,
    Alignment,
    Axis,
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
        "mail": Rect(780, -165, 100, 50),  # centred in a column 140 wide, level with reader
        "bank": Rect(760, 115, 140, 50),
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


def right_of(target, gap=230):
    return DirectionalConstraint(Direction.RIGHT_OF, target, gap)


def below(target, gap):
    return DirectionalConstraint(Direction.BELOW, target, gap)


@pytest.mark.parametrize("people", [1, 2, 5])
def test_people_stay_left_when_another_box_is_placed(people):
    persons = [node(f"p{i}", 0, w=180, h=180) for i in range(people)]
    alone = solve(*persons, node("shop", 1))

    placed = solve(*persons, node("shop", 1), node("mail", 2, y=below("shop", 120)))

    assert all(placed[f"p{i}"] == alone[f"p{i}"] for i in range(people))
    assert placed["shop"] == alone["shop"]
    assert placed["mail"] == Rect(410, placed["shop"].bottom + 120, 100, 50)


def test_an_unplaced_box_takes_the_middle_of_its_column_when_its_neighbour_is_placed():
    placed = solve(
        node("reader", 0, h=180),
        node("admin", 0, h=180),
        node("shop", 1),
        node("anilist", 2, y=below("shop", 120)),
        node("stripe", 2),
    )

    assert placed["stripe"].center.y == placed["shop"].center.y == 0
    assert placed["stripe"].left == placed["shop"].right + 230


@pytest.mark.parametrize("people", [1, 2, 5])
def test_an_unplaced_box_moves_below_the_placed_box_that_has_its_spot(people):
    placed = solve(
        node("p0", 0, w=180, h=180),
        *(node(f"p{i}", 0, w=180, h=180) for i in range(1, people)),
        node("shop", 1, h=120, x=right_of("p0")),
        node("anilist", 2, x=right_of("shop")),
        node("stripe", 2),
        node("bank", 2),
    )

    assert placed["anilist"].center.y == placed["shop"].center.y == placed["p0"].center.y
    assert placed["stripe"].left == placed["anilist"].left
    assert placed["stripe"].top >= placed["anilist"].bottom + 80
    assert placed["bank"].top == placed["stripe"].bottom + 80
    assert [placed[f"p{i}"].left for i in range(people)] == [0] * people


def test_a_box_moves_down_with_everything_placed_against_it():
    placed = solve(
        node("reader", 0),
        node("admin", 0),
        node("shop", 1),
        node("mail", 0, y=DirectionalConstraint(Direction.ABOVE, "admin", 60)),
    )

    assert placed["mail"].top == placed["reader"].bottom + 80
    assert placed["admin"].top == placed["mail"].bottom + 60


def test_an_unplaced_box_moves_below_a_box_at_a_fixed_position():
    fixed = {"x": AbsoluteConstraint(Axis.X, 340), "y": AbsoluteConstraint(Axis.Y, -10)}
    placed = solve(node("reader", 0), node("mail", 2, **fixed), node("shop", 1))

    assert placed["mail"] == Rect(340, -10, 100, 50)
    assert placed["shop"] == Rect(330, 120, 100, 50)
    assert placed["reader"].center.y == 0


@pytest.mark.parametrize(
    "height",
    [AbsoluteConstraint(Axis.Y, 400), AlignedConstraint(Alignment.MIDDLE, "admin")],
)
def test_a_box_placed_only_by_its_height_keeps_its_column(height):
    placed = solve(
        node("reader", 0, w=180, h=200),
        node("admin", 0, w=180, h=200),
        node("shop", 1),
        node("mail", 2, w=140),
        node("bank", 2, y=height),
    )

    assert placed["bank"].center.x == placed["mail"].center.x
    assert placed["bank"].y == (400 if height == AbsoluteConstraint(Axis.Y, 400) else placed["admin"].center.y - 25)


def person(id, column, w=180, x=None, y=None):
    return LayoutNode(
        id=id, kind="person", shape="person", size=Size(w, person_height(w)), x=x, y=y, column=column
    )


def body_middle(rect):
    return (rect.top + person_body_top(rect.w) + rect.bottom) / 2


def test_externals_are_level_with_the_bodies_of_as_many_people():
    placed = solve(
        person("reader", 0),
        person("admin", 0),
        node("shop", 1),
        node("mail", 2),
        node("bank", 2, h=90),
    )

    assert placed["mail"].center.y == pytest.approx(body_middle(placed["reader"]))
    assert placed["bank"].center.y == pytest.approx(body_middle(placed["admin"]))
    assert body_middle(placed["reader"]) == pytest.approx(-body_middle(placed["admin"]))
    assert placed["shop"].center.y == 0


def test_a_lone_person_and_external_are_level_with_the_scope():
    placed = solve(person("reader", 0), node("shop", 1), node("mail", 2))

    assert body_middle(placed["reader"]) == pytest.approx(0)
    assert placed["shop"].center.y == placed["mail"].center.y == 0


def test_the_middle_of_a_person_is_the_middle_of_the_body():
    placed = solve(
        person("reader", 0),
        node("shop", 1, x=right_of("reader")),
        node("mail", 2, x=right_of("shop"), y=AlignedConstraint(Alignment.MIDDLE, "reader")),
        person("admin", 0, w=240, x=right_of("mail")),
    )

    middle = body_middle(placed["reader"])
    assert placed["shop"].center.y == pytest.approx(middle)
    assert placed["mail"].center.y == pytest.approx(middle)
    assert body_middle(placed["admin"]) == pytest.approx(middle)


def test_an_unplaced_external_is_level_with_the_person_who_has_none_beside_them():
    placed = solve(
        person("reader", 0),
        person("admin", 0, y=below("reader", 120)),
        node("shop", 1, x=right_of("reader")),
        node("anilist", 2, x=right_of("shop")),
        node("stripe", 2),
    )

    assert placed["anilist"].center.y == pytest.approx(body_middle(placed["reader"]))
    assert placed["stripe"].center.y == pytest.approx(body_middle(placed["admin"]))
    assert placed["stripe"].left == placed["anilist"].left


def test_unplaced_people_are_level_with_placed_externals():
    placed = solve(
        person("reader", 0),
        person("admin", 0),
        node("shop", 1),
        node("anilist", 2, x=right_of("shop"), y=AbsoluteConstraint(Axis.Y, -200)),
        node("stripe", 2, y=below("anilist", 250)),
    )

    assert body_middle(placed["reader"]) == pytest.approx(placed["anilist"].center.y)
    assert body_middle(placed["admin"]) == pytest.approx(placed["stripe"].center.y)


def test_an_external_without_a_counterpart_keeps_to_the_scope():
    placed = solve(
        person("reader", 0),
        person("admin", 0),
        node("shop", 1, x=right_of("reader")),
        node("stripe", 2),
    )

    assert placed["stripe"].center.y == pytest.approx(0)

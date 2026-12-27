import random

import pytest

from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.grid import Grid, crosses, overlaps
from vellum.domain.layout.paths import grown


def _grid(boxes):
    grid = Grid()
    for id, rect in boxes:
        grid.add(id, rect)
    return grid


def _crossed_by_hand(boxes, points):
    segments = list(zip(points, points[1:]))
    return [id for id, rect in boxes if any(crosses(p, q, rect) for p, q in segments)]


@pytest.mark.parametrize("seed", range(20))
def test_a_line_crosses_the_same_boxes_as_a_check_of_every_box(seed):
    rng = random.Random(seed)
    # Reaches past Grid.MAX_CELLS cells, with corners on cell borders and negative coordinates.
    reach = Grid.CELL * (Grid.MAX_CELLS + 20)

    def coord():
        return rng.choice((rng.uniform(-reach, reach), Grid.CELL * rng.randint(-80, 80)))

    boxes = [
        (f"b{i}", Rect(coord(), coord(), rng.uniform(20, 900), rng.uniform(20, 900)))
        for i in range(400)
    ]
    boxes.append(("big", Rect(-reach, -reach / 2, 2 * reach, reach)))
    grid = _grid(boxes)

    for _ in range(40):
        a, bend, b = coord(), coord(), coord()
        points = (Point(a, a), Point(bend, a), Point(bend, b), Point(b, b))
        expected = _crossed_by_hand(boxes, points)
        assert grid.crossed(points) == expected
        assert grid.is_crossed(points) == bool(expected)


def test_a_line_that_only_touches_a_box_does_not_cross_it():
    grid = _grid([("a", Rect(0, 0, 100, 100))])
    along_the_edge = (Point(-50, 100), Point(150, 100))

    assert grid.crossed(along_the_edge) == []
    assert not grid.is_crossed(along_the_edge)


def test_a_line_to_a_far_away_box_is_looked_up_by_box_not_by_cell():
    far = Grid.CELL * 1e12
    grid = _grid([("a", Rect(0, 0, 100, 100)), ("b", Rect(far, 0, 100, 100))])

    assert grid.crossed((Point(50, 50), Point(far + 50, 50))) == ["a", "b"]


@pytest.mark.parametrize("seed", range(10))
def test_a_rect_with_a_margin_hits_the_same_boxes_as_a_check_of_every_box(seed):
    rng = random.Random(seed)

    def rect(size):
        at = lambda: rng.choice((rng.uniform(-3000, 3000), Grid.CELL * rng.randint(-10, 10)))
        return Rect(at(), at(), rng.uniform(5, size), rng.uniform(5, size))

    boxes = [(f"b{i % 30}", rect(300)) for i in range(60)]
    grid = _grid(boxes)

    for _ in range(200):
        asked, margin = rect(rng.choice((200, 6000))), rng.choice((0.0, 5.0))
        found = {id for id, box in boxes if overlaps(grown(asked, margin), box)}
        assert grid.hits(asked, margin) == bool(found)
        assert grid.hits_other(asked, "b0", margin) == bool(found - {"b0"})

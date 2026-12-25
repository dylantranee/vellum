from vellum.domain.layout.geometry import Point
from vellum.domain.layout.jumps import find_jumps
from vellum.domain.layout.scene import Jump


def line(*points):
    return [Point(x, y) for x, y in points]


LEVEL = line((0, 50), (200, 50))


def upright(x):
    return line((x, 0), (x, 100))


def test_the_level_line_jumps_over_the_upright_one():
    assert find_jumps([LEVEL, upright(80)]) == [(Jump(74, 86, 50),), ()]


def test_jumps_come_in_the_order_of_the_arrow():
    [found, *_] = find_jumps([LEVEL[::-1], upright(80), upright(120)])

    assert found == (Jump(114, 126, 50), Jump(74, 86, 50))


def test_lines_close_together_share_one_jump():
    [found, *_] = find_jumps([LEVEL, upright(80), upright(94)])

    assert found == (Jump(74, 100, 50),)


def test_there_is_none_on_a_bend_or_on_the_arrowhead():
    bent = line((0, 0), (0, 50), (200, 50))

    assert find_jumps([bent, upright(11), upright(185)]) == [(), (), ()]


def test_an_arrow_that_only_touches_another_has_none():
    assert find_jumps([LEVEL, line((80, 50), (80, 100))]) == [(), ()]

"""Boxes placed below, or above, the boxes of one row form a row too."""

import pytest

from tests.svgquery import parse_svg

LONG = ' desc="one two three four five six seven eight nine ten eleven twelve thirteen fourteen"'


def source(a="", b="", c="", d="", more="", arrows=""):
    return (
        f'system s "S" {{\n  container a "A"{a}\n  container b "B"{b}\n'
        f'  container c "C"{c}\n  container d "D"{d}\n{more}}}\n{arrows}'
    )


@pytest.fixture
def draw(compile_diagram):
    def draw(text):
        result = compile_diagram.execute(text)
        assert result.errors == ()
        return parse_svg(result.drawing("containers-s").svg)

    return draw


def middle(node):
    return pytest.approx(node.y + node.h / 2, abs=0.02)


@pytest.mark.parametrize("where, sign", [("below", 1), ("above", -1)])
@pytest.mark.parametrize("tall", ["a", "c"])
def test_boxes_of_different_heights_are_level(draw, where, sign, tall):
    doc = draw(source(**{"c": f" {where} a", "d": f" {where} b", tall: (f" {where} a" if tall == "c" else "") + LONG}))

    a, b, c, d = (doc.node(id) for id in "abcd")
    assert c.h != d.h or a.h != b.h
    assert c.y + c.h / 2 == middle(d)
    gaps = [(low.y - high.bottom) for high, low in ((a, c), (b, d))] if sign > 0 else [
        (low.y - high.bottom) for high, low in ((c, a), (d, b))
    ]
    assert min(gaps) == pytest.approx(100, abs=0.02)


def test_the_row_below_that_one_is_level_too(draw):
    more = f'  container e "E" below c{LONG}\n  container f "F" below d\n'
    doc = draw(source(c=" below a" + LONG, d=" below b", more=more))

    assert doc.node("e").y + doc.node("e").h / 2 == middle(doc.node("f"))


def test_a_written_gap_is_kept(draw):
    doc = draw(source(a=LONG, c=" below a gap=60", d=" below b"))

    assert doc.node("c").y - doc.node("a").bottom == pytest.approx(60, abs=0.02)
    assert doc.node("d").y - doc.node("b").bottom == pytest.approx(100, abs=0.02)


def test_it_stays_level_when_a_label_makes_one_gap_larger(draw):
    label = "sends the order and the address and the payment details of every customer and then asks for a receipt"
    doc = draw(source(c=" below a", d=" below b", arrows=f'a -> c "{label}"\n'))

    assert doc.node("c").y - doc.node("a").bottom > 100
    assert doc.node("c").y + doc.node("c").h / 2 == middle(doc.node("d"))


def test_boxes_below_different_rows_are_left_alone(draw):
    doc = draw(source(c=" below a", d=" below c", a=LONG))

    assert doc.node("d").y - doc.node("c").bottom == pytest.approx(100, abs=0.02)

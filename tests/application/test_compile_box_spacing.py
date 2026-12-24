"""With no view, no frame and nothing placed, boxes stand as far apart as in a context view."""

import pytest

from tests.svgquery import parse_svg

BOXES = 'person u "User"\nsystem s "Shop"\nsystem p "Payments"\nu -> s "buys from"\ns -> p "charges cards"\n'


def draw(compile_diagram, source):
    result = compile_diagram.execute(source)
    assert result.errors == ()
    return parse_svg(result.svg)


def gaps(doc, *ids):
    boxes = [doc.node(id) for id in ids]
    return [b.x - a.right for a, b in zip(boxes, boxes[1:])]


def test_boxes_are_230_apart(compile_diagram):
    assert gaps(draw(compile_diagram, BOXES), "u", "s", "p") == pytest.approx([230, 230])


def test_people_above_each_other_stay_80_apart(compile_diagram):
    doc = draw(compile_diagram, 'person v "Visitor"\n' + BOXES)

    assert doc.node("u").y - doc.node("v").bottom == pytest.approx(80)


def test_a_file_with_a_frame_keeps_its_spacing(compile_diagram):
    doc = draw(compile_diagram, 'person u "User"\nsystem s "Shop" { container w "Web" }\nsystem p "Payments"\n')

    assert gaps(doc, "u", "w", "p") == pytest.approx([160, 160])


def test_placing_a_box_where_it_already_was_does_not_move_it(compile_diagram):
    doc = draw(compile_diagram, BOXES.replace('"Shop"', '"Shop" right-of u').replace('"Payments"', '"Payments" right-of s'))

    assert gaps(doc, "u", "s", "p") == pytest.approx([230, 230])

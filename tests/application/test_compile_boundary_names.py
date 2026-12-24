"""An arrow's label keeps off the name of a boundary."""

import pytest

from tests.svgquery import label_rect, parse_svg
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram
from vellum.domain.layout.metrics import BOUNDARY_LABEL_INSET

NAME_HEIGHT = 20 * 1.3 + 13 * 1.3


def draw(source):
    result = CompileDiagram(
        AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()
    ).execute(source)
    assert result.errors == ()
    return parse_svg(result.svg), result.warnings


def covers_name(doc, label, boundary, name_width):
    x, y, w, h = label_rect(doc.labels()[label])
    b = doc.boundary(boundary)
    left, bottom = b.x + BOUNDARY_LABEL_INSET, b.bottom - BOUNDARY_LABEL_INSET
    return x < left + name_width and left < x + w and y < bottom and bottom - NAME_HEIGHT < y + h


def type_line_width():
    return EstimatedTextLayout().measure("[Software System]", 13, False)


@pytest.mark.parametrize("gap", [130, 200, 300])
def test_a_label_leaving_through_the_bottom_keeps_off_the_name(gap):
    doc, warnings = draw(
        'system s "Shop" { container web "Web App" }\n'
        'system pay "Payments"\n'
        'web -> pay "charges cards"\n'
        f"view containers s {{\n  pay below web gap={gap}\n}}\n"
    )

    assert not covers_name(doc, "web->pay", "s", type_line_width())
    assert warnings == ()


def test_a_label_keeps_off_the_name_without_a_view():
    doc, warnings = draw(
        'system s "Shop" { container web "Web App" }\n'
        'system pay "Payments" below web gap=200\n'
        'web -> pay "charges cards"\n'
    )

    assert not covers_name(doc, "web->pay", "s", type_line_width())
    assert warnings == ()


def test_a_label_entering_through_the_bottom_keeps_off_the_name():
    doc, _ = draw(
        'system s "Shop" { container web "Web App" }\n'
        'system pay "Payments" below web gap=100\n'
        'pay -> web "confirms payments"\n'
    )

    assert not covers_name(doc, "pay->web", "s", type_line_width())


def test_a_label_with_nowhere_else_to_go_covers_the_name_with_a_warning():
    doc, warnings = draw(
        'system s "An online shop with a very long name" { container web "Web App" }\n'
        'system pay "Payments" below web gap=100\n'
        'web -> pay "charges cards"\n'
    )

    assert [w.message for w in warnings] == ["label of web -> pay covers the name of 's'"]

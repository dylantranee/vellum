"""A compile result holds one drawing per view; a file with no view has one."""

import pytest

from vellum.application.dto import CompileResult, DiagramSummary, Drawing

SOURCE = 'person a "A"\ncontainer b "B" right-of a\na -> b "uses"\n'


def test_a_file_with_no_view_has_one_drawing_called_diagram_with_no_label(compile_diagram):
    result = compile_diagram.execute(SOURCE)

    [drawing] = result.drawings
    assert (drawing.key, drawing.label) == ("diagram", "")
    assert drawing.svg.startswith("<svg")
    assert drawing.summary == DiagramSummary(people=1, systems=0, containers=1, relationships=1)


def test_the_only_drawing_is_the_results_svg_and_summary(compile_diagram):
    result = compile_diagram.execute(SOURCE)

    [drawing] = result.drawings
    assert (result.svg, result.summary) == (drawing.svg, drawing.summary)
    assert result.drawing("diagram") is drawing


def test_a_source_with_an_error_has_no_drawings(compile_diagram):
    result = compile_diagram.execute('person a "A"\na -> b "uses"\n')

    assert result.drawings == ()
    assert result.svg is None


def test_with_several_drawings_none_of_them_is_the_results_own():
    counts = DiagramSummary(people=1, systems=0, containers=0, relationships=0)
    first = Drawing("landscape", "Landscape", "<svg/>", counts)
    second = Drawing("context-s", "Context", "<svg/>", counts)
    result = CompileResult((first, second))

    assert (result.svg, result.summary) == (None, None)
    assert result.drawing("context-s") is second
    with pytest.raises(KeyError):
        result.drawing("containers-s")

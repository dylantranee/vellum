"""CheckDiagram validates source (syntax, model and layout) without rendering."""

import pytest

from tests.fakes import FixedWidthTextLayout
from vellum.adapters.antlr.parser import AntlrModelSourceParser


@pytest.fixture
def check_diagram():
    from vellum.application.check_diagram import CheckDiagram

    return CheckDiagram(parser=AntlrModelSourceParser(), text_layout=FixedWidthTextLayout())


def test_valid_source_checks_clean(check_diagram):
    result = check_diagram.execute('person a "A"\nperson b "B" right-of a\na -> b "uses"\n')

    assert result.ok
    assert result.errors == ()
    assert result.warnings == ()


def test_layout_errors_are_reported_with_their_position(check_diagram):
    result = check_diagram.execute(
        'person a "A"\n'
        'person b "B" right-of a gap=10\n'
        'person c "C" right-of a gap=10\n'
    )

    assert not result.ok
    [error] = result.errors
    assert (error.line, error.col) == (3, 8)

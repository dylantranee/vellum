"""CheckDiagram validates source (syntax, model and layout) without rendering."""

import pytest

from tests.fakes import FixedWidthTextLayout
from vd.adapters.antlr.parser import AntlrModelSourceParser


@pytest.fixture
def check_diagram():
    from vd.application.check_diagram import CheckDiagram

    return CheckDiagram(parser=AntlrModelSourceParser(), text_layout=FixedWidthTextLayout())


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_valid_source_checks_clean(check_diagram):
    result = check_diagram.execute('person a "A"\nperson b "B" right-of a\na -> b "uses"\n')

    assert result.ok
    assert result.errors == ()
    assert result.warnings == ()

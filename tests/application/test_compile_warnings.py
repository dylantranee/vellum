"""A warning names the arrow it concerns and carries that relationship's
position, so its row in the playground moves the cursor there."""

import pytest

from tests.fakes import FixedWidthTextLayout
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.check_diagram import CheckDiagram

THROUGH_B = (
    'person a "A" x: 0 y: 0\n'
    'person b "B" x: 300 y: 0\n'
    'person c "C" x: 600 y: 0\n'
    'a -> c "goes through b with a long description label"\n'
)

CROWDED = (
    'person a "A" x: 0 y: 0\n'
    'person b "B" x: 250 y: 0\n'
    'a -> b "a very long description that will not fit between"\n'
    'b -> a "another long label also between these two"\n'
)


def _warnings(result):
    return [(w.line, w.col, w.length, w.message) for w in result.warnings]


def test_a_warning_is_placed_on_the_relationship_it_concerns(compile_diagram):
    result = compile_diagram.execute(THROUGH_B)

    # 'a -> c' is 6 characters, from column 1 of line 4.
    assert _warnings(result) == [
        (4, 1, 6, "arrow a -> c crosses b"),
        (4, 1, 6, "label of a -> c overlaps an element or label"),
    ]
    assert result.warnings[0].snippet == (
        'a -> c "goes through b with a long description label"\n^^^^^^'
    )


def test_each_warning_finds_its_own_relationship(compile_diagram):
    result = compile_diagram.execute(CROWDED)

    assert _warnings(result) == [
        (3, 1, 6, "label of a -> b overlaps an element or label"),
        (4, 1, 6, "label of b -> a overlaps an element or label"),
    ]


def test_check_reports_the_same_warnings():
    check_diagram = CheckDiagram(AntlrModelSourceParser(), FixedWidthTextLayout())

    assert _warnings(check_diagram.execute(THROUGH_B))[0] == (4, 1, 6, "arrow a -> c crosses b")

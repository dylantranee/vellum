"""Every bad token of a statement is reported, one error each, in source order
(docs/language.md, "When errors are reported")."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

SIDES = "expected top, bottom, left or right"
KINDS = "expected person, container or system"


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message, e.suggestion) for e in caught.value.errors]


@pytest.mark.xfail(strict=True, reason="red")
def test_both_unknown_endpoints_of_a_relationship_are_reported():
    assert _errors('x -> y "uses"\n') == [
        (1, 1, "unknown element 'x'", None),
        (1, 6, "unknown element 'y'", None),
    ]


@pytest.mark.xfail(strict=True, reason="red")
def test_an_unknown_endpoint_and_an_unknown_side_are_both_reported():
    assert _errors('person p "P"\np -> y "uses" from=lft\n') == [
        (2, 6, "unknown element 'y'", None),
        (2, 20, f"unknown side 'lft'; {SIDES}", "left"),
    ]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_theme_for_an_unknown_kind_is_an_error_without_attributes():
    assert _errors("theme persn\n") == [(1, 7, f"unknown kind 'persn'; {KINDS}", "person")]

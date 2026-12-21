"""References to a declaration that failed add no errors, but the other end of
the same relationship or placement is still checked in the same pass."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message.split(";")[0], e.length) for e in caught.value.errors]


@pytest.mark.xfail(strict=True)
def test_an_unknown_target_of_a_failed_source_is_reported():
    assert _errors('person a "A" color=#zzz\nperson b "B"\na -> zz "uses"\n') == [
        (1, 20, "invalid color '#zzz'", 4),
        (3, 6, "unknown element 'zz'", 2),
    ]


def test_an_unknown_source_of_a_failed_target_is_reported():
    assert _errors('person a "A" color=#zzz\nperson b "B"\nzz -> a "uses"\n') == [
        (1, 20, "invalid color '#zzz'", 4),
        (3, 1, "unknown element 'zz'", 2),
    ]


def test_both_failed_endpoints_add_no_errors():
    assert _errors('person a "A" color=#zzz\nperson b "B" color=#yyy\na -> b "uses"\n') == [
        (1, 20, "invalid color '#zzz'", 4),
        (2, 20, "invalid color '#yyy'", 4),
    ]


def test_an_unknown_placement_target_is_reported_next_to_a_failed_declaration():
    assert _errors('person a "A" color=#zzz\nperson c "C" right-of zz\n') == [
        (1, 20, "invalid color '#zzz'", 4),
        (2, 23, "unknown element 'zz'", 2),
    ]


def test_a_failed_declarations_own_placement_is_skipped():
    assert _errors('person a "A" color=#zzz right-of zz\n') == [
        (1, 20, "invalid color '#zzz'", 4),
    ]

"""Each declaration kind accepts its own attribute names, each at most once."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    [error] = caught.value.errors
    return error


@pytest.mark.xfail(strict=True, reason="red")
def test_misspelled_attribute_is_reported_at_its_name_with_a_suggestion():
    error = _error('person a "A" dsc="hello"\n')

    # 'person a "A" ' is 13 characters, so 'dsc' starts at column 14.
    assert (error.line, error.col) == (1, 14)
    assert error.message == "a person has no 'dsc'; expected desc or color"
    assert error.suggestion == "desc"
    assert error.snippet == 'person a "A" dsc="hello"\n' + " " * 13 + "^^^"


def test_repeated_attribute_is_reported_at_its_second_name():
    error = _error('person a "A" desc="a" desc="b"\n')

    # 'person a "A" desc="a" ' is 22 characters: the second 'desc' is at column 23.
    assert (error.line, error.col) == (1, 23)
    assert "duplicate attribute 'desc'" in error.message


@pytest.mark.xfail(strict=True, reason="red")
def test_a_repeated_unknown_attribute_gets_one_error_per_name_not_two():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A" colr=#fff colr=#000\n')

    # 'person a "A" ' is 13 characters and 'person a "A" colr=#fff ' is 23.
    assert [(e.line, e.col, e.message.split(";")[0]) for e in caught.value.errors] == [
        (1, 14, "a person has no 'colr'"),
        (1, 24, "a person has no 'colr'"),
    ]

"""Each declaration kind accepts its own attribute names, each at most once."""

import pytest

from vd.adapters.antlr.parser import AntlrModelSourceParser
from vd.application.dto import SourceError


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    [error] = caught.value.errors
    return error


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_misspelled_attribute_is_reported_at_its_name_with_a_suggestion():
    error = _error('person a "A" dsc="hello"\n')

    # 'person a "A" ' is 13 characters, so 'dsc' starts at column 14.
    assert (error.line, error.col) == (1, 14)
    assert "unknown attribute 'dsc'" in error.message
    assert error.suggestion == "desc"
    assert error.snippet == 'person a "A" dsc="hello"\n' + " " * 13 + "^^^"

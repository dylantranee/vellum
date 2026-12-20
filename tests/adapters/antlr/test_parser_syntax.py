import pytest

from vd.adapters.antlr.parser import AntlrModelSourceParser
from vd.application.dto import SourceError


def test_missing_quotes_around_a_name_is_a_syntax_error_at_the_name():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person reader "Reader"\nperson admin Admin\n')

    [error] = caught.value.errors
    # 'person admin ' is 13 characters, so the bare name is at column 14.
    assert (error.line, error.col) == (2, 14)
    assert "Admin" in error.message


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_input_ending_mid_declaration_is_reported_after_the_last_token():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nperson b "B" right-of a gap=\n')

    [error] = caught.value.errors
    # 'person b "B" right-of a gap=' is 28 characters, so column 29 follows it.
    assert (error.line, error.col) == (2, 29)
    assert "NUMBER" in error.message
    assert error.snippet == 'person b "B" right-of a gap=\n' + " " * 28 + "^"

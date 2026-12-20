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

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError


@pytest.mark.xfail(strict=True, reason="red")
def test_missing_quotes_around_a_name_is_a_syntax_error_at_the_name():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person reader "Reader"\nperson admin Admin\n')

    [error] = caught.value.errors
    # 'person admin ' is 13 characters, so the bare name is at column 14.
    assert (error.line, error.col) == (2, 14)
    assert error.message == 'expected a name in quotes, e.g. "Reader"'


@pytest.mark.xfail(strict=True, reason="red")
def test_input_ending_mid_declaration_is_reported_after_the_last_token():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nperson b "B" right-of a gap=\n')

    [error] = caught.value.errors
    # 'person b "B" right-of a gap=' is 28 characters, so column 29 follows it.
    assert (error.line, error.col) == (2, 29)
    assert error.message == "expected a number after 'gap='"
    assert error.snippet == 'person b "B" right-of a gap=\n' + " " * 28 + "^"


def test_a_character_the_language_does_not_use_is_named_in_plain_words():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nperson b "B"\na -t b "uses"\n')

    error = caught.value.errors[0]
    assert error.message == "unexpected character '-'"
    assert (error.line, error.col) == (3, 3)
    assert error.snippet == "a -t b \"uses\"\n  ^"


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    [error] = caught.value.errors
    return error


@pytest.mark.xfail(strict=True, reason="red")
def test_a_missing_token_is_reported_after_the_last_token_not_on_the_next_line():
    error = _error('person a\nperson b "B"\n')

    # 'person a' is 8 characters, so column 9 follows it.
    assert (error.line, error.col) == (1, 9)
    assert error.message == 'expected a name in quotes, e.g. "Reader"'
    assert error.snippet == "person a\n" + " " * 8 + "^"


@pytest.mark.xfail(strict=True, reason="red")
def test_an_id_that_looks_like_a_keyword_is_not_a_misspelt_keyword_in_a_relationship():
    error = _error('person system1 "S"\nperson a "A"\na -> system1 tech="x"\n')

    # 'a -> system1 ' is 13 characters: 'tech', where the description belongs, is at column 14.
    assert (error.line, error.col) == (3, 14)
    assert error.message == "expected a description in quotes"
    assert error.suggestion is None


@pytest.mark.xfail(strict=True, reason="red")
def test_an_id_that_looks_like_a_keyword_is_not_a_misspelt_keyword_in_a_declaration():
    error = _error('person person2\nperson a "A"\n')

    # 'person person2' is 14 characters, so column 15 follows it.
    assert (error.line, error.col) == (1, 15)
    assert error.message == 'expected a name in quotes, e.g. "Reader"'
    assert error.suggestion is None

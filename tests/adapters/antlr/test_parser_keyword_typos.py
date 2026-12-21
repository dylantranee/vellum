"""A misspelt keyword is suggested only where that keyword can appear."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

PRELUDE = 'person a "A"\nperson b "B"\n'


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return caught.value.errors[0]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_misspelt_hyphenated_keyword_is_one_word_with_a_suggestion():
    error = _error('person a "A"\nperson b "B" rigt-of a\n')

    # 'person b "B" ' is 13 characters: 'rigt-of' starts at column 14.
    assert (error.line, error.col, error.length) == (2, 14, len("rigt-of"))
    assert (error.message, error.suggestion) == ("unknown keyword 'rigt-of'", "right-of")


def test_a_hyphen_between_two_words_that_are_no_keyword_stays_a_stray_character():
    error = _error('person a "A"\nperson b "B" foo-bar a\n')

    assert (error.message, error.suggestion) == ("unexpected character '-'", None)


@pytest.mark.xfail(strict=True, reason="red")
def test_a_stray_word_on_its_own_line_suggests_no_placement_keyword():
    error = _error('person a "A"\nhello\n')

    assert (error.message, error.suggestion) == ("expected '->' after 'hello'", None)


@pytest.mark.xfail(strict=True, reason="red")
def test_a_placement_keyword_is_not_suggested_after_a_relationship():
    error = _error(f'{PRELUDE}a -> b "x" belw a\n')

    assert error.suggestion is None


@pytest.mark.parametrize(
    "source, keyword",
    [
        ('person a "A" belw a\n', "below"),
        (f"{PRELUDE}person c \"C\"\n  belw a\n", "below"),
        ('person a "A" x: belw a\n', "below"),
        ('system s "S" {\n  containr c "C"\n}\n', "container"),
        ('person a "A"\npersn b "B"\n', "person"),
    ],
)
def test_a_misspelt_keyword_is_suggested_where_it_fits(source, keyword):
    error = _error(source)

    assert error.message.startswith("unknown keyword ")
    assert error.suggestion == keyword


@pytest.mark.xfail(strict=True, reason="red")
def test_a_misspelt_theme_kind_suggests_the_kind():
    error = _error("theme persn color=#fff\n")

    assert error.suggestion == "person"


def test_an_attribute_without_its_equals_sign_is_missing_the_equals_sign():
    error = _error('person a "A" desc "x"\n')

    assert error.message == "missing '=' after 'desc'"

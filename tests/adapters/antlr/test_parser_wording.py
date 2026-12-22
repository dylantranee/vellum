"""Syntax errors say what the writer most likely meant, in the language's own
words, with a hint where the fix is known."""

import pytest

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

PRELUDE = 'person a "A"\nperson b "B"\n'


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    error = caught.value.errors[0]
    return error.line, error.col, error.message, error.suggestion, error.hint


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize(
    "source, expected",
    [
        ("person admin\n", (1, 13, 'expected a name in quotes, e.g. "Admin"', None, None)),
        (
            f'{PRELUDE}a -> "b" "x"\n',
            (3, 6, "expected an element id after '->'", None, "write b without quotes"),
        ),
        ('person a "A"\na -> container "x"\n', (2, 6, "'container' is a keyword", None, None)),
        ('person person "P"\n', (1, 8, "'person' is a keyword", None, None)),
        ('person gap "P"\n', (1, 8, "'gap' is a keyword", None, None)),
        ('person a "A" =\n', (1, 14, "expected an attribute name before '='", None, None)),
        (
            f'{PRELUDE}person c "C" gap=20\n',
            (3, 14, "'gap' must follow right-of, left-of, above or below", None, None),
        ),
        (
            'reader "Reader" desc="x"\n',
            (1, 1, "expected person, container or system before 'reader'", None, None),
        ),
        ('system s "S" { } desc="x"\n', (1, 18, "attributes of system 's' go before '{'", None, None)),
        ("person a 'A'\n", (1, 10, "names use double quotes", None, None)),
        (f'{PRELUDE}a > b "x"\n', (3, 3, "unexpected character '>'", "->", None)),
        (f'{PRELUDE}a - b "x"\n', (3, 3, "unexpected character '-'", "->", None)),
        ('person a "A" x: -60\n', (1, 17, "numbers can't be negative", None, None)),
        ('person a "A"\n\ufeffperson b "B"\n', (2, 1, "unexpected byte-order mark", None, None)),
        ('person a "A"\x00\n', (1, 13, "unexpected character U+0000", None, None)),
        ("person a \u201cA\u201d\n", (1, 10, "unexpected character '\u201c'", '"', None)),
    ],
)
def test_a_syntax_error_says_what_was_most_likely_meant(source, expected):
    assert _error(source) == expected


@pytest.mark.xfail(strict=True)
def test_a_byte_order_mark_at_the_start_of_the_file_is_skipped():
    parsed = AntlrModelSourceParser().parse('\ufeffperson a "A"\n')

    assert [p.id.value for p in parsed.model.persons] == ["a"]


@pytest.mark.parametrize(
    "source, expected",
    [
        (f"{PRELUDE}a ->\nb -> a \"x\"\n", (3, 5, "expected an element id after '->'", None, None)),
        (
            f'{PRELUDE}person c "C" right-of\nperson d "D"\n',
            (3, 22, "expected an element id after 'right-of'", None, None),
        ),
    ],
)
def test_a_keyword_on_the_next_line_is_not_taken_for_the_missing_id(source, expected):
    assert _error(source) == expected


@pytest.mark.xfail(strict=True)
def test_the_fallback_words_match_the_other_messages():
    from vellum.adapters.antlr.errors import expected_words

    words = expected_words({VellumParser.ID, VellumParser.STRING, VellumParser.NUMBER})

    assert words == "a name in quotes, a number or an element id"

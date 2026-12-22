import re

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

PRELUDE = 'person a "A"\nperson b "B"\n'


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return caught.value.errors[0]


@pytest.mark.parametrize(
    "source, message",
    [
        ("person a\n", 'expected a name in quotes, e.g. "A"'),
        ("person a 12\n", 'expected a name in quotes, e.g. "A"'),
        ("person admin Admin\n", 'expected a name in quotes, e.g. "Admin"'),
        (f"{PRELUDE}a -> b\n", "expected a description in quotes"),
        (f"{PRELUDE}person c \"C\" right-of\n", "expected an element id after 'right-of'"),
        (f"{PRELUDE}person c \"C\" right-of a gap=\n", "expected a number after 'gap='"),
        ('person a "A" desc=\n', "expected a value after 'desc='"),
        ('person a "A" desc= right-of b\n', "expected a value after 'desc='"),
        (f"{PRELUDE}person c \"C\" right-of a gap 20\n", "missing '=' after 'gap'"),
        ('person a "A" }\n', "unexpected '}'"),
        ('person a "A" "extra"\n', "unexpected '\"extra\"'"),
        ('system s "S" {\n  container c "C"\n', "missing '}' to close system 's'"),
        ('system s "S" {\n  person p "P"\n}\n', "only containers can go inside a system"),
        ("a ->\n", "expected an element id after '->'"),
        ("a\n", "expected '->' after 'a'"),
        ('person 1a "A"\n', "an id must start with a letter or '_'"),
        ('person a "A\n', "missing closing '\"'"),
    ],
)
def test_syntax_errors_are_in_plain_words(source, message):
    assert _error(source).message == message


def test_a_hash_comment_is_pointed_at_the_comment_marker():
    error = _error('# the reader\nperson a "A"\n')

    assert (error.message, error.suggestion) == ("unexpected character '#'", "//")
    assert (error.line, error.col) == (1, 1)


@pytest.mark.parametrize(
    "source",
    [
        "theme\n",
        'theme "x"\n',
        "person\n",
        'a -> b "x" from\n',
        'person a "A" x: 12 y:\n',
        'person a "A" x:\n',
        'system s "S" { a -> b "x" }\n',
        'person a "A" gap=3\n',
        "}\n",
        'person a "A" align-left\n',
        "a -> 1 \"x\"\n",
        'theme person colr #fff\n',
    ],
)
def test_no_syntax_error_names_a_parser_token(source):
    message = _error(source).message

    assert not re.search(r"\b(STRING|ID|NUMBER|HEX|AXIS|EOF)\b|<EOF>|\{'", message)
    assert not re.search(r"mismatched|extraneous|no viable|end of input|one of| at '", message)


@pytest.mark.parametrize(
    "source, at, message, suggestion, hint",
    [
        ('system s "S" {\n  container b "B" right of a\n}\n', (2, 19), "unknown keyword 'right'", "right-of", None),
        ('system s "S" {\n  container b "B" abov a\n}\n', (2, 19), "unknown keyword 'abov'", "above", None),
        ('group "G" {\n  person b "B" left of a\n}\n', (2, 16), "unknown keyword 'left'", "left-of", None),
        (
            'system s "S" {\n  container b "B" right-of a gap=200px\n}\n',
            (2, 37),
            "a number takes no unit",
            None,
            "write 200",
        ),
        (f'{PRELUDE}person c "C" right-of a gap=20px\n', (3, 31), "a number takes no unit", None, "write 20"),
        ('person a "A" x: 20px\n', (1, 19), "a number takes no unit", None, "write 20"),
        (
            'container k "K" {\n  component a "A"\n  a -> k "x"\n}\n',
            (3, 3),
            "an arrow goes outside the container",
            None,
            None,
        ),
        ('person a "A" x=200\n', (1, 14), "a person has no 'x'; expected desc or color", None, "write x: 200"),
    ],
)
def test_a_habit_from_another_language_is_told_what_to_write(source, at, message, suggestion, hint):
    error = _error(source)

    assert ((error.line, error.col), error.message) == (at, message)
    assert (error.suggestion, error.hint) == (suggestion, hint)


def test_an_arrow_after_a_block_that_is_not_closed_blames_the_block():
    error = _error('system s "S" {\n  container a "A"\na -> a "x"\n')

    assert error.message == "missing '}' to close system 's'"

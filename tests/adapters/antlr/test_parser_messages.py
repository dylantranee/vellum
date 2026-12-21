"""Syntax errors are worded in the language's own terms, never in the parser's
token names."""

import re

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

PRELUDE = 'person a "A"\nperson b "B"\n'


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return caught.value.errors[0]


pytestmark = pytest.mark.xfail(strict=True, reason="red")


@pytest.mark.parametrize(
    "source, message",
    [
        ("person a\n", 'expected a name in quotes, e.g. "Reader"'),
        ("person a 12\n", 'expected a name in quotes, e.g. "Reader"'),
        ("person admin Admin\n", 'expected a name in quotes, e.g. "Reader"'),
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

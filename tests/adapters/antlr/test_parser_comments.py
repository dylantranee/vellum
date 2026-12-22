"""Comments stay on the lexer's hidden channel, so a highlighter can see them,
without moving where syntax errors are reported."""

import pytest
from antlr4 import InputStream, Token

from vellum.adapters.antlr.generated.VellumLexer import VellumLexer
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    [error] = caught.value.errors
    return error


def test_the_lexer_keeps_a_comment_on_the_hidden_channel():
    tokens = VellumLexer(InputStream('person a "A" // the reader\n')).getAllTokens()

    [comment] = [t for t in tokens if t.type == VellumLexer.LINE_COMMENT]
    assert comment.text == "// the reader"
    assert comment.channel == Token.HIDDEN_CHANNEL


def test_end_of_input_error_lands_on_the_last_real_token_before_a_trailing_comment():
    error = _error('person a "A"\nperson b "B" right-of a gap= // pending\n')

    # 'person b "B" right-of a gap=' is 28 characters, so column 29 follows it.
    assert (error.line, error.col) == (2, 29)
    assert error.snippet == 'person b "B" right-of a gap= // pending\n' + " " * 28 + "^"


def test_misspelled_keyword_followed_by_a_comment_keeps_its_suggestion():
    error = _error('person reader "Reader"\npersn // the admin\nadmin "Admin"\n')

    assert (error.line, error.col) == (2, 1)
    assert error.suggestion == "person"


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message, e.suggestion, e.length) for e in caught.value.errors]


HASH = "unexpected character '#'"
BLOCK = "unexpected '/*'; comments start with '//'"


@pytest.mark.parametrize(
    "source, errors",
    [
        ('# note\nperson a "A"\n', [(1, 1, HASH, "//", 1)]),
        ('person a "A"\n# a note\nperson b "B"\n', [(2, 1, HASH, "//", 1)]),
        ('/* c */\nperson a "A"\n', [(1, 1, BLOCK, None, 2)]),
        ('/* a\n   b */\nperson a "A"\n', [(1, 1, BLOCK, None, 2)]),
        ('person a "A" /* the reader */\nperson b "B"\n', [(1, 14, BLOCK, None, 2)]),
        ('/* c\nperson a "A"\n', [(1, 1, BLOCK, None, 2)]),
    ],
)
def test_a_comment_in_another_language_is_one_error(source, errors):
    assert _errors(source) == errors


def test_a_comment_after_a_broken_statement_is_its_own_error():
    assert _errors("person a\n# note\n") == [
        (1, 9, 'expected a name in quotes, e.g. "Reader"', None, 1),
        (2, 1, HASH, "//", 1),
    ]


@pytest.mark.parametrize(
    "source, errors",
    [
        ('#todo the reader\nperson a "A"\n', [(1, 1, HASH, "//", 1)]),
        ('/* a */ /* b */\nperson a "A"\n', [(1, 1, BLOCK, None, 2)]),
    ],
)
def test_a_line_of_comments_in_another_language_is_one_error(source, errors):
    assert _errors(source) == errors


def test_a_color_on_the_line_after_its_attribute_is_not_a_comment():
    AntlrModelSourceParser().parse('person a "A" color=\n#fff\n')

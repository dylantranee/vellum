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

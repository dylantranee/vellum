"""Collects ANTLR syntax errors as ``DiagramError``s with 1-based line and column,
a source snippet and, for a misspelled keyword, a suggestion."""

from __future__ import annotations

from antlr4 import Token
from antlr4.error.ErrorListener import ErrorListener

from vellum.adapters.antlr.diagnostics import snippet, suggest
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.application.dto import DiagramError

KEYWORDS = [
    name.strip("'")
    for name in VellumParser.literalNames
    if name.strip("'").replace("-", "").isalpha()
]


_LEXER_ERROR = "token recognition error at: "

# Tokens followed by an id (or, after '=', a value): a word there fills that
# slot and is not a misspelt keyword.
_BEFORE_ID = {
    "person", "container", "system", "theme", "->", "=",
    "right-of", "left-of", "above", "below",
    "align-left", "align-right", "align-center", "align-top", "align-bottom", "align-middle",
}


def _previous_default(stream, token):
    """The nearest token before ``token`` on the default channel, skipping
    hidden ones such as comments, or None at the start of input."""
    index = token.tokenIndex - 1
    while index >= 0:
        previous = stream.get(index)
        if previous.channel == Token.DEFAULT_CHANNEL:
            return previous
        index -= 1
    return None


def _misspelled_keyword(recognizer, offending):
    """The ID token at or just before ``offending`` that is close to a keyword,
    with that keyword."""
    if offending is None or not hasattr(recognizer, "getTokenStream"):
        return None
    stream = recognizer.getTokenStream()
    candidates = [offending]
    previous = _previous_default(stream, offending)
    if previous is not None:
        candidates.insert(0, previous)
    for token in candidates:
        before = _previous_default(stream, token)
        if before is not None and before.text in _BEFORE_ID:
            continue
        if token.type == VellumParser.ID:
            keyword = suggest(token.text, KEYWORDS)
            if keyword is not None:
                return token, keyword
    return None


def _before_eof(recognizer, offending):
    """The last real token when ``offending`` is end of input, else None."""
    if offending is None or offending.type != Token.EOF or offending.tokenIndex == 0:
        return None
    if not hasattr(recognizer, "getTokenStream"):
        return None
    return _previous_default(recognizer.getTokenStream(), offending)


def _missing_before(recognizer, offending, msg):
    """For a missing token, the last real token when ``offending`` starts a
    later line, else None."""
    if offending is None or not msg.startswith("missing ") or not hasattr(recognizer, "getTokenStream"):
        return None
    previous = _previous_default(recognizer.getTokenStream(), offending)
    if previous is None or previous.line >= offending.line:
        return None
    return previous


class CollectingErrorListener(ErrorListener):
    def __init__(self, source: str = "") -> None:
        self.source = source
        self.errors: list[DiagramError] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:  # noqa: N802
        length = len(offendingSymbol.text) if offendingSymbol is not None else 1
        if offendingSymbol is None and msg.startswith(_LEXER_ERROR):
            # The lexer reports the text it consumed; the first character is the stray one.
            msg = f"unexpected character '{msg[len(_LEXER_ERROR) + 1 : -1][:1]}'"
        previous = _before_eof(recognizer, offendingSymbol)
        if previous is not None:
            msg = msg.replace("'<EOF>'", "end of input")
        else:
            previous = _missing_before(recognizer, offendingSymbol, msg)
            if previous is not None:
                msg = msg.removesuffix(f" at '{offendingSymbol.text}'")
        if previous is not None:
            # Point just after the last real token, not at a later line.
            line, column, length = previous.line, previous.column + len(previous.text), 1
        suggestion = None
        typo = _misspelled_keyword(recognizer, offendingSymbol)
        if typo is not None:
            token, suggestion = typo
            line, column, length = token.line, token.column, len(token.text)
            msg = f"unknown keyword '{token.text}'"
        self.errors.append(
            DiagramError(
                msg, line, column + 1, snippet(self.source, line, column + 1, length), suggestion, length
            )
        )

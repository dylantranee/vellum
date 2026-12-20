"""Collects ANTLR syntax errors as ``VDError``s with 1-based line and column,
a source snippet and, for a misspelled keyword, a suggestion."""

from __future__ import annotations

from antlr4.error.ErrorListener import ErrorListener

from vd.adapters.antlr.diagnostics import snippet, suggest
from vd.adapters.antlr.generated.VDParser import VDParser
from vd.application.dto import VDError

KEYWORDS = [
    name.strip("'")
    for name in VDParser.literalNames
    if name.strip("'").replace("-", "").isalpha()
]


def _misspelled_keyword(recognizer, offending):
    """The ID token at or just before ``offending`` that is close to a keyword,
    with that keyword."""
    if offending is None or not hasattr(recognizer, "getTokenStream"):
        return None
    stream = recognizer.getTokenStream()
    candidates = [offending]
    if offending.tokenIndex > 0:
        candidates.insert(0, stream.get(offending.tokenIndex - 1))
    for token in candidates:
        if token.type == VDParser.ID:
            keyword = suggest(token.text, KEYWORDS)
            if keyword is not None:
                return token, keyword
    return None


class CollectingErrorListener(ErrorListener):
    def __init__(self, source: str = "") -> None:
        self.source = source
        self.errors: list[VDError] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:  # noqa: N802
        length = len(offendingSymbol.text) if offendingSymbol is not None else 1
        suggestion = None
        typo = _misspelled_keyword(recognizer, offendingSymbol)
        if typo is not None:
            token, suggestion = typo
            line, column, length = token.line, token.column, len(token.text)
            msg = f"unknown keyword '{token.text}'"
        self.errors.append(
            VDError(msg, line, column + 1, snippet(self.source, line, column + 1, length), suggestion)
        )

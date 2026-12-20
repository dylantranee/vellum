"""Collects ANTLR syntax errors as ``VDError``s with 1-based line and column."""

from __future__ import annotations

from antlr4.error.ErrorListener import ErrorListener

from vd.application.dto import VDError


class CollectingErrorListener(ErrorListener):
    def __init__(self) -> None:
        self.errors: list[VDError] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e) -> None:  # noqa: N802
        self.errors.append(VDError(msg, line, column + 1))

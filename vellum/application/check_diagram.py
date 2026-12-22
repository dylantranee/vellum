"""Use case: validate Vellum source (syntax, model and layout) without rendering."""

from __future__ import annotations

from vellum.application.compile_diagram import lay_out
from vellum.application.dto import CheckResult
from vellum.application.ports import ModelSourceParser, TextLayout


class CheckDiagram:
    def __init__(self, parser: ModelSourceParser, text_layout: TextLayout) -> None:
        self._parser = parser
        self._text = text_layout

    def execute(self, source: str) -> CheckResult:
        outcome = lay_out(self._parser, self._text, source)
        return CheckResult(warnings=outcome.warnings, errors=outcome.errors, notes=outcome.notes)

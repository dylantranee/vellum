"""Data transfer objects crossing the application boundary."""

from __future__ import annotations

from dataclasses import dataclass, field

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.values import ElementId


@dataclass(frozen=True)
class SourceSpan:
    """1-based line, 0-based column (ANTLR convention), of a declaration."""

    line: int
    col: int
    length: int = 0


@dataclass(frozen=True)
class DiagramError:
    message: str
    line: int
    col: int
    snippet: str = ""
    suggestion: str | None = None


@dataclass(frozen=True)
class ParsedDiagram:
    model: C4Model
    spans: dict[ElementId, SourceSpan] = field(default_factory=dict)
    source: str = ""


@dataclass(frozen=True)
class CompileResult:
    """``svg`` is None when ``errors`` is non-empty."""

    svg: str | None
    warnings: tuple[str, ...] = ()
    errors: tuple[DiagramError, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors


class SourceError(Exception):
    """Raised by ``ModelSourceParser.parse`` for syntax or model errors, already
    mapped to source positions."""

    def __init__(self, errors: tuple[DiagramError, ...]) -> None:
        super().__init__("; ".join(f"{e.line}:{e.col} {e.message}" for e in errors))
        self.errors = errors


@dataclass(frozen=True)
class CheckResult:
    warnings: tuple[str, ...] = ()
    errors: tuple[DiagramError, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors

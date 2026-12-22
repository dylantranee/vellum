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
    length: int | None = None
    suggestion_line: int | None = None
    hint: str | None = None
    """Shown instead of "did you mean", when the fix is not a near miss."""


@dataclass(frozen=True)
class DiagramNote:
    """Context for an error, at a token it concerns: not a problem of its own."""

    message: str
    line: int
    col: int
    length: int | None = None


@dataclass(frozen=True)
class DiagramWarning:
    """A problem that does not stop the drawing, at the relationship it concerns."""

    message: str
    line: int
    col: int
    length: int | None = None
    snippet: str = ""


@dataclass(frozen=True)
class ParsedDiagram:
    """``relationship_spans`` follows ``model.relationships``."""

    model: C4Model
    spans: dict[ElementId, SourceSpan] = field(default_factory=dict)
    source: str = ""
    relationship_spans: tuple[SourceSpan, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()


@dataclass(frozen=True)
class DiagramSummary:
    people: int
    systems: int
    containers: int
    relationships: int

    @classmethod
    def of(cls, model: C4Model) -> DiagramSummary:
        return cls(
            people=len(model.persons),
            systems=len(model.systems),
            containers=len(model.containers),
            relationships=len(model.relationships),
        )


@dataclass(frozen=True)
class CompileResult:
    """``svg`` and ``summary`` are None when ``errors`` is non-empty."""

    svg: str | None
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    summary: DiagramSummary | None = None
    notes: tuple[DiagramNote, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors


class SourceError(Exception):
    """Raised by ``ModelSourceParser.parse`` for syntax or model errors, already
    mapped to source positions."""

    def __init__(
        self, errors: tuple[DiagramError, ...], notes: tuple[DiagramNote, ...] = ()
    ) -> None:
        super().__init__("; ".join(f"{e.line}:{e.col} {e.message}" for e in errors))
        self.errors = errors
        self.notes = notes


@dataclass(frozen=True)
class CheckResult:
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    notes: tuple[DiagramNote, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(frozen=True)
class AttributeReference:
    """An attribute name and, for an enum-valued one, its allowed values; for a
    free-form one, an example value as it is written in source."""

    name: str
    choices: tuple[str, ...] | None = None
    example: str | None = None


@dataclass(frozen=True)
class PlacementReference:
    directions: tuple[str, ...]
    alignments: tuple[str, ...]
    gap: str
    axes: tuple[str, ...]
    gap_example: str | None = None
    axis_examples: tuple[str, ...] | None = None
    statements: tuple[str, ...] = ()
    """The statement keywords that take placement."""


@dataclass(frozen=True)
class BlockReference:
    """The statements that hold others between ``open`` and ``close``, mapped
    to the statement keywords allowed inside."""

    open: str
    close: str
    holds: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class LanguageReference:
    """The vocabulary of the language, for the playground's cheat sheet.

    ``attributes`` maps each declaration kind (the statements plus
    ``relationship``) to the attributes it accepts.
    """

    statements: tuple[str, ...]
    attributes: dict[str, tuple[AttributeReference, ...]]
    placement: PlacementReference
    relationship_arrow: str
    theme_targets: tuple[str, ...]
    blocks: BlockReference | None = None

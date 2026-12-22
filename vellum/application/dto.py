from __future__ import annotations

from dataclasses import dataclass, field

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.entities import Component, Container, Person, SoftwareSystem
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, Name, ViewId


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
class ViewSpans:
    """Where the parts of one written view are.

    ``scope`` is the scope's id after ``view KIND``, or the kind when there is
    none. ``placed`` maps each placed element to its id on its first placement
    line. ``sides`` maps the (source, target) of each side line to its
    ``a -> b``, and ``hidden`` each hidden element to its id. ``references`` is every id the view's lines name (placed
    elements, their targets, hidden elements, arrow ends), in source order."""

    scope: SourceSpan
    placed: dict[ElementId, SourceSpan] = field(default_factory=dict)
    sides: dict[tuple[ElementId, ElementId], SourceSpan] = field(default_factory=dict)
    references: tuple[tuple[ElementId, SourceSpan], ...] = ()
    hidden: dict[ElementId, SourceSpan] = field(default_factory=dict)


@dataclass(frozen=True)
class ZeroGap:
    """``element`` is placed against ``target`` with ``gap=0``, at ``span``."""

    element: ElementId
    target: ElementId
    span: SourceSpan


@dataclass(frozen=True)
class ParsedDiagram:
    """``relationship_spans`` follows ``model.relationships``; ``view_spans`` has
    every written view. ``zero_gaps`` are by view, None for the implicit one."""

    model: C4Model
    spans: dict[ElementId, SourceSpan] = field(default_factory=dict)
    source: str = ""
    relationship_spans: tuple[SourceSpan, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()
    view_spans: dict[ViewId, ViewSpans] = field(default_factory=dict)
    zero_gaps: dict[ViewId | None, tuple[ZeroGap, ...]] = field(default_factory=dict)
    group_spans: dict[Name, SourceSpan] = field(default_factory=dict)


@dataclass(frozen=True)
class DiagramSummary:
    """Counts of what one drawing shows, its boundaries included."""

    people: int
    systems: int
    containers: int
    relationships: int
    components: int = 0

    @classmethod
    def of(cls, projection: Projection) -> DiagramSummary:
        shown = [s.element for s in (*projection.boxes, *projection.boundaries)]

        def count(kind: type) -> int:
            return sum(isinstance(element, kind) for element in shown)

        return cls(
            people=count(Person),
            systems=count(SoftwareSystem),
            containers=count(Container),
            relationships=len(projection.arrows),
            components=count(Component),
        )


@dataclass(frozen=True)
class Drawing:
    """One view's drawing. ``key`` names it in files and links ("context-mangahub",
    or "diagram" for the implicit view); ``label`` is its tab, empty for that one."""

    key: str
    label: str
    svg: str
    summary: DiagramSummary


@dataclass(frozen=True)
class CompileResult:
    """``drawings`` is empty when ``errors`` is not."""

    drawings: tuple[Drawing, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()
    errors: tuple[DiagramError, ...] = ()
    notes: tuple[DiagramNote, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors

    @property
    def svg(self) -> str | None:
        """The only drawing's SVG; None when there are none or several."""
        return self.drawings[0].svg if len(self.drawings) == 1 else None

    @property
    def summary(self) -> DiagramSummary | None:
        """The only drawing's summary; None when there are none or several."""
        return self.drawings[0].summary if len(self.drawings) == 1 else None

    def drawing(self, key: str) -> Drawing:
        """Raises ``KeyError`` when no drawing has ``key``."""
        for drawing in self.drawings:
            if drawing.key == key:
                return drawing
        raise KeyError(key)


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
class ViewReference:
    """How a view is written. ``kinds`` maps each view kind to the statement
    keyword of the scope it takes, None when it takes none; ``sides`` are the
    attributes of an arrow line inside a view."""

    keyword: str
    kinds: dict[str, str | None]
    hide: str
    sides: tuple[AttributeReference, ...]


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
    nested: tuple[str, ...] = ()
    """The statements that only stand inside a block."""
    views: ViewReference | None = None

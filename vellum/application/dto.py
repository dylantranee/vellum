from __future__ import annotations

from dataclasses import dataclass, field

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.entities import Component, Container, Person, SoftwareSystem
from vellum.domain.model.projection import Projection
from vellum.domain.model.values import ElementId, Name, ViewId


@dataclass(frozen=True)
class SourceSpan:
    """1-based ``line``, 0-based ``col`` (ANTLR convention)."""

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
    """Context for an error, not a problem of its own."""

    message: str
    line: int
    col: int
    length: int | None = None


@dataclass(frozen=True)
class DiagramWarning:
    """Does not stop the drawing."""

    message: str
    line: int
    col: int
    length: int | None = None
    snippet: str = ""


@dataclass(frozen=True)
class ViewSpans:
    """``scope`` is at the view's kind when it has no scope. ``placed`` is at each element's
    first placement line. ``references`` is every id the view's lines name, in source order."""

    scope: SourceSpan
    placed: dict[ElementId, SourceSpan] = field(default_factory=dict)
    sides: dict[tuple[ElementId, ElementId], SourceSpan] = field(default_factory=dict)
    references: tuple[tuple[ElementId, SourceSpan], ...] = ()
    hidden: dict[ElementId, SourceSpan] = field(default_factory=dict)


@dataclass(frozen=True)
class ZeroGap:
    element: ElementId
    target: ElementId
    span: SourceSpan


@dataclass(frozen=True)
class ParsedDiagram:
    """``relationship_spans`` follows ``model.relationships``. ``zero_gaps`` has None for those
    outside the views, and ``view_spans`` only the written views. ``inside_spans`` and
    ``inside_gaps`` are of the placements in the braces of a system or a container.
    ``target_spans`` is where each declaration names what its element is placed against."""

    model: C4Model
    spans: dict[ElementId, SourceSpan] = field(default_factory=dict)
    source: str = ""
    relationship_spans: tuple[SourceSpan, ...] = ()
    warnings: tuple[DiagramWarning, ...] = ()
    view_spans: dict[ViewId, ViewSpans] = field(default_factory=dict)
    zero_gaps: dict[ViewId | None, tuple[ZeroGap, ...]] = field(default_factory=dict)
    inside_spans: dict[ViewId, ViewSpans] = field(default_factory=dict)
    inside_gaps: dict[ViewId, tuple[ZeroGap, ...]] = field(default_factory=dict)
    target_spans: dict[tuple[ElementId, ElementId], SourceSpan] = field(default_factory=dict)
    group_spans: dict[Name, SourceSpan] = field(default_factory=dict)


@dataclass(frozen=True)
class DiagramSummary:
    """Boundaries are counted too."""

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
    """The only drawing of a file with no view has the ``key`` "diagram" and no ``label``."""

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
        return self.drawings[0].svg if len(self.drawings) == 1 else None

    @property
    def summary(self) -> DiagramSummary | None:
        return self.drawings[0].summary if len(self.drawings) == 1 else None

    def drawing(self, key: str) -> Drawing:
        for drawing in self.drawings:
            if drawing.key == key:
                return drawing
        raise KeyError(key)


class SourceError(Exception):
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
    """``choices`` are the words it takes. ``example``, as written in source, is for an
    attribute that takes other values, with or without ``choices``."""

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
    coordinate_examples: tuple[str, ...] | None = None
    statements: tuple[str, ...] = ()
    """The statement keywords that take placement."""


@dataclass(frozen=True)
class BlockReference:
    """``holds`` maps a statement to the statement keywords allowed inside."""

    open: str
    close: str
    holds: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class ViewReference:
    """``kinds`` maps each view kind to the keyword of the scope it takes, None for no scope."""

    keyword: str
    kinds: dict[str, str | None]
    hide: str
    sides: tuple[AttributeReference, ...]
    forms: tuple[str, ...] = ()


@dataclass(frozen=True)
class LanguageReference:
    """The keys of ``attributes`` are the statements plus ``relationship``."""

    statements: tuple[str, ...]
    attributes: dict[str, tuple[AttributeReference, ...]]
    placement: PlacementReference
    relationship_arrow: str
    theme_targets: tuple[str, ...]
    blocks: BlockReference | None = None
    nested: tuple[str, ...] = ()
    """The statements that only stand inside a block."""
    views: ViewReference | None = None
    forms: dict[str, tuple[str, ...]] = field(default_factory=dict)
    """The ways each key of ``attributes`` is written, for a reader: words stand for a block's contents."""

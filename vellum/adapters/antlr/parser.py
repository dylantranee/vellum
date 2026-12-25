from __future__ import annotations

import re
from collections import Counter
from dataclasses import replace

from antlr4 import CommonTokenStream, InputStream, Token

from vellum.adapters.antlr.diagnostics import either, snippet, suggest, suggest_id
from vellum.adapters.antlr.errors import CollectingErrorListener
from vellum.adapters.antlr.generated.VellumLexer import VellumLexer
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.recovery import (
    StatementRecovery,
    hide_foreign_comments,
    mark_block_placements,
    mark_relationship_sources,
    mark_view_lines,
    mark_view_scopes,
    one_per_statement,
)
from vellum.adapters.antlr.misspelt import UnknownReference, blame_declarations
from vellum.adapters.antlr.vocabulary import ATTRIBUTES, CHOICES, TEXT_ATTRIBUTES, VIEW_SIDES
from vellum.application.dto import (
    DiagramError,
    DiagramWarning,
    ParsedDiagram,
    SourceError,
    SourceSpan,
    ViewSpans,
    ZeroGap,
)
from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import (
    ConflictingPlacement,
    ConflictingSides,
    DuplicateElement,
    DuplicateGroup,
    DuplicateRelationship,
    DuplicateTheme,
    DuplicateView,
    InvalidColor,
    MissingSides,
    ModelError,
    SystemReference,
    TooManyViews,
    UnknownElement,
    UnknownTheme,
    UnknownViewKind,
    WrongScope,
)
from vellum.domain.model.invalid import LengthOutOfRange
from vellum.domain.model.values import (
    COLOR_NAMES,
    Absolute,
    Aligned,
    Alignment,
    ArrowSides,
    Axis,
    AxisPlacement,
    Color,
    ContainerShape,
    Description,
    Direction,
    Directional,
    ElementId,
    ElementKind,
    Length,
    Name,
    Side,
    Technology,
    ViewId,
    ViewKind,
)

# What the language calls an enum's values, where that differs from the attribute name.
_CHOICE_WORDS = {Side: "side"}


_ESCAPE = re.compile(r"\\.")


def _unquote(token_text: str) -> str:
    body = token_text[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


def _value(ctx) -> str:
    text = ctx.getText()
    return _unquote(text) if ctx.STRING() is not None else text


def _attributes(decl) -> dict[str, str]:
    return {a.ID().getText(): _value(a.value()) for a in _attribute_contexts(decl)}


_PLACEABLE = (
    VellumParser.PersonDeclContext,
    VellumParser.SystemDeclContext,
    VellumParser.ContainerDeclContext,
    VellumParser.ComponentDeclContext,
)


_HOLDS_ARROWS = (
    VellumParser.StatementContext,
    VellumParser.GroupDeclContext,
    VellumParser.SystemDeclContext,
    VellumParser.ContainerDeclContext,
)


def _attribute_contexts(decl) -> list:
    if isinstance(decl, _PLACEABLE):
        return [p.attribute() for p in decl.property_() if p.attribute() is not None]
    return list(decl.attribute())


def _value_tokens(decl) -> dict[str, object]:
    return {a.ID().getText(): a.value().start for a in _attribute_contexts(decl)}


def _opt(cls, value: str | None):
    return cls(value) if value is not None else None


def _axis_placement(relation, gap: Length | None) -> AxisPlacement:
    target = ElementId(relation.ID().getText())
    if relation.direction() is not None:
        return Directional(Direction(relation.direction().getText()), target, gap)
    return Aligned(Alignment(relation.alignment().getText()), target)


def _placements(decl) -> list:
    return [p.placement() for p in decl.property_() if p.placement() is not None]


def _span(token) -> SourceSpan:
    return SourceSpan(token.line, token.column, len(token.text))


def _arrow_span(decl) -> SourceSpan:
    source, target = decl.source, decl.target
    if target.line != source.line:
        return _span(source)
    return SourceSpan(source.line, source.column, target.column + len(target.text) - source.column)


def _end_of(decl, error: ModelError):
    if isinstance(error, DuplicateRelationship):
        return decl.source
    id = getattr(getattr(error, "element_id", None), "value", None)
    return {decl.source.text: decl.source, decl.target.text: decl.target}.get(id)


def _ensure_view_kind(kind: str) -> None:
    if kind not in {k.value for k in ViewKind}:
        raise UnknownViewKind(kind)


def _ensure_kind(kind: str) -> None:
    if kind not in {k.value for k in ElementKind}:
        raise UnknownTheme(kind)


class _Translator:
    def __init__(self, source: str) -> None:
        self.source = source
        self.model = C4Model()
        self.view_spans: dict[ViewId, ViewSpans] = {}
        self.inside_spans: dict[ViewId, ViewSpans] = {}
        self.inside_gaps: dict[ViewId, tuple[ZeroGap, ...]] = {}
        self.over_view_limit = False
        self.spans: dict[ElementId, SourceSpan] = {}
        self.group_spans: dict[Name, SourceSpan] = {}
        self.relationship_spans: list[SourceSpan] = []
        self.errors: list[DiagramError] = []
        self.warnings: list[DiagramWarning] = []
        self.unknown: list[UnknownReference] = []
        self.references: Counter[str] = Counter()
        self.failed: set[int] = set()
        self.declared_twice: set[ElementId] = set()
        self.failed_ids: set[str] = set()
        self.themed: dict[ElementKind, int] = {}
        self.drawn: dict[tuple[ElementId, ElementId, Description], tuple[str, int]] = {}
        self.zero_gaps: dict[ViewId | None, tuple[ZeroGap, ...]] = {}
        self.target_spans: dict[tuple[ElementId, ElementId], SourceSpan] = {}
        self.reported: set[tuple[int, int, str]] = set()

    def run(self, step, token, locate=None) -> bool:
        """A model error is reported at the token ``locate(error)`` returns, else at ``token``."""
        try:
            step()
        except ModelError as error:
            if isinstance(error, UnknownElement) and error.element_id.value in self.failed_ids:
                return False
            if isinstance(error, DuplicateElement):
                self.declared_twice.add(error.element_id)
            elif not isinstance(error, UnknownElement) and self.declared_twice & set(error.element_ids):
                return False
            if isinstance(error, TooManyViews):
                if self.over_view_limit:
                    return False
                self.over_view_limit = True
            if locate is not None:
                token = locate(error) or token
            suggestion = suggestion_line = None
            if isinstance(error, UnknownElement):
                suggestion = suggest_id(error.element_id.value, self._declared_ids())
                if suggestion is not None:
                    suggestion_line = self.spans[ElementId(suggestion)].line
            elif isinstance(error, InvalidColor):
                suggestion = suggest(error.color.value, COLOR_NAMES)
            elif isinstance(error, UnknownTheme):
                suggestion = suggest(error.kind, [k.value for k in ElementKind])
            elif isinstance(error, UnknownViewKind):
                suggestion = suggest(error.kind, [k.value for k in ViewKind])
            message = str(error)
            if isinstance(error, DuplicateElement):
                message = f"{message} on line {self.spans[error.element_id].line}"
            elif isinstance(error, DuplicateGroup):
                message = f"{message} on line {self.group_spans[error.name].line}"
            elif isinstance(error, DuplicateRelationship):
                text, line = self.drawn[error.source, error.target, error.description]
                message = f"{error.source} -> {error.target} {text} is already drawn on line {line}"
            elif isinstance(error, DuplicateTheme):
                message = f"{message} on line {self.themed[error.kind]}"
            elif isinstance(error, DuplicateView):
                message = f"{message} on line {self.view_spans[error.view].scope.line}"
            if (token.line, token.column, message) in self.reported:
                return False
            self.reported.add((token.line, token.column, message))
            if isinstance(error, MissingSides) or (isinstance(error, WrongScope) and error.scope is None):
                reported = self.error_at(message, token.line, token.column + len(token.text), 1)
            else:
                reported = self.error(message, token, suggestion, suggestion_line)
            if isinstance(error, UnknownElement) and suggestion is None:
                kinds = either(k.value for k in ElementKind)
                reported = replace(reported, hint=f"declare it with {kinds}")
            if isinstance(error, SystemReference):
                # Only in a view, of what it looks inside, and its line can be left out.
                self.warnings.append(
                    DiagramWarning(
                        message, reported.line, reported.col, reported.length, reported.snippet
                    )
                )
                return False
            self.errors.append(reported)
            if isinstance(error, UnknownElement):
                self.unknown.append(UnknownReference(error.element_id.value, reported))
            return False
        return True

    def valid_attributes(self, decl) -> bool:
        if isinstance(decl, VellumParser.ViewSidesContext):
            owner, allowed = "an arrow in a view", VIEW_SIDES
        else:
            kind, allowed = ATTRIBUTES[type(decl)]
            owner = f"a {kind}"
        ok = True
        seen: set[str] = set()
        for attribute in _attribute_contexts(decl):
            name = attribute.ID().getText()
            if name not in allowed:
                error = self.error(
                    f"{owner} has no '{name}'; expected {either(allowed)}",
                    attribute.ID().getSymbol(),
                    suggest(name, allowed),
                )
                number = attribute.value().NUMBER()
                placeable = isinstance(decl, _PLACEABLE)
                if placeable and number is not None and name in [axis.value for axis in Axis]:
                    error = replace(error, hint=f"write {name}: {number}")
                self.errors.append(error)
                ok = False
            elif name in seen:
                self.errors.append(
                    self.error(f"'{name}' is already set", attribute.ID().getSymbol())
                )
                ok = False
            elif not self.valid_quoting(name, attribute.value()):
                ok = False
            seen.add(name)
        return ok

    def valid_quoting(self, name: str, value) -> bool:
        quoted = value.STRING() is not None
        if (name in TEXT_ATTRIBUTES) == quoted:
            return True
        if quoted:
            message, hint = f"{name} takes a value without quotes", f"write {_value(value)}"
        else:
            message, hint = f"{name} takes text in quotes", f'write "{value.getText()}"'
        reported = self.error(message, value.start)
        self.errors.append(replace(reported, hint=hint))
        return False

    def valid_text(self, string, kind: type[Name] | type[Description]) -> bool:
        return self.run(lambda: kind(_unquote(string.text)), string)

    def escapes(self, stream) -> None:
        for token in stream.tokens:
            if token.type != VellumParser.STRING or token.channel != Token.DEFAULT_CHANNEL:
                continue
            for match in _ESCAPE.finditer(token.text):
                if match.group() in ('\\"', "\\\\"):
                    continue
                self.errors.append(
                    self.error_at(
                        f"unknown escape '{match.group()}'; use \\\" or \\\\",
                        token.line,
                        token.column + match.start(),
                        2,
                    )
                )

    def valid_choices(self, decl) -> bool:
        choices = CHOICES.get(type(decl), {})
        ok = True
        for attribute in _attribute_contexts(decl):
            enum = choices.get(attribute.ID().getText())
            value = _value(attribute.value())
            allowed = [e.value for e in enum] if enum else []
            if enum and value not in allowed:
                token = attribute.value().start
                self.errors.append(
                    self.error(
                        f"unknown {_CHOICE_WORDS.get(enum, attribute.ID().getText())} '{value}';"
                        f" expected {either(allowed)}",
                        token,
                        suggest(value, allowed),
                    )
                )
                ok = False
        return ok

    def error(
        self, message: str, token, suggestion: str | None = None, suggestion_line: int | None = None
    ) -> DiagramError:
        return self.error_at(
            message, token.line, token.column, len(token.text), suggestion, suggestion_line
        )

    def error_at(
        self,
        message: str,
        line: int,
        column: int,
        length: int,
        suggestion: str | None = None,
        suggestion_line: int | None = None,
    ) -> DiagramError:
        """``column`` is 0-based."""
        col = column + 1
        return DiagramError(
            message,
            line,
            col,
            snippet(self.source, line, col, length),
            suggestion,
            length,
            suggestion_line,
        )

    def _declared_ids(self) -> list[str]:
        m = self.model
        return [e.id.value for e in (*m.persons, *m.systems, *m.containers, *m.components)]

    def group(self, decl) -> Name | None:
        """None if it has an error, which is reported."""
        token = decl.STRING().getSymbol()
        if not self.valid_text(token, Name):
            return None
        name = Name(_unquote(token.text))
        if not self.run(lambda: self.model.add_group(name), token):
            return None
        self.group_spans[name] = _span(token)
        return name

    def declare(self, decl, parent: ElementId | Name | None) -> None:
        """``parent`` is the element or group whose block ``decl`` is in."""
        token = decl.ID().getSymbol()
        if isinstance(decl, VellumParser.PersonDeclContext):
            step = lambda: self._person(decl, parent)  # noqa: E731
        elif isinstance(decl, VellumParser.SystemDeclContext):
            step = lambda: self._system(decl, parent)  # noqa: E731
        elif isinstance(decl, VellumParser.ComponentDeclContext):
            step = lambda: self._component(decl, parent)  # noqa: E731
        else:
            step = lambda: self._container(decl, parent)  # noqa: E731
        text = self.valid_text(decl.STRING().getSymbol(), Name) & self.valid_descriptions(decl)
        if not (text and self.valid_attributes(decl) and self.valid_choices(decl)):
            self._failed(decl)
            return
        values = _value_tokens(decl)

        def locate(error: ModelError):
            return values.get("color") if isinstance(error, InvalidColor) else None

        if self.run(step, token, locate):
            self.spans[ElementId(token.text)] = _span(token)
        else:
            self._failed(decl)

    def valid_descriptions(self, decl) -> bool:
        ok = True
        for attribute in _attribute_contexts(decl):
            string = attribute.value().STRING()
            if attribute.ID().getText() == "desc" and string is not None:
                ok = self.valid_text(string.getSymbol(), Description) and ok
        return ok

    def _failed(self, decl) -> None:
        self.failed.add(id(decl))
        if decl.ID().getText() not in self._declared_ids():
            self.failed_ids.add(decl.ID().getText())

    def place(self, decl) -> None:
        placements = _placements(decl)
        token = decl.ID().getSymbol()
        if id(decl) in self.failed:
            return
        for placement in placements:
            if placement.relation() is not None:
                self.references[placement.relation().ID().getText()] += 1
            self._place(token, placement, None)

    def _length(self, number, word: str) -> Length | None:
        """None if it is out of range, which is reported. The grammar has no negative numbers."""
        try:
            return Length(float(number.text))
        except LengthOutOfRange as error:
            self.errors.append(self.error(f"{word} must be at most {error.limit:g}", number))
            return None

    def place_inside(self, scope: ElementId, line) -> None:
        """A placement line in the braces of ``scope``."""
        element = line.PLACED().getSymbol()
        known = [self._known(element)]
        for placement in line.placement():
            relation = placement.relation()
            if relation is not None:
                known.append(self._known(relation.ID().getSymbol()))
        if not all(known) or scope not in self.spans:
            return
        for placement in line.placement():
            self._place(element, placement, None, scope)

    def _place(self, element, placement, view: ViewId | None, scope: ElementId | None = None) -> None:
        """With ``scope`` it is for the drawing of what that holds."""
        element_id = ElementId(element.text)

        def locate(error: ModelError):
            if isinstance(error, SystemReference) and error.use == "place":
                return element
            return keyword if isinstance(error, ConflictingPlacement) else None

        drawing: list[ViewId] = []

        def put(axis_placement: AxisPlacement) -> None:
            if scope is None:
                self.model.place(element_id, axis_placement, view)
            else:
                drawing.append(self.model.place_inside(scope, element_id, axis_placement))

        if placement.NUMBER() is not None:
            keyword = placement.AXIS().getSymbol()
            axis = Axis(placement.AXIS().getText()[0])
            length = self._length(placement.NUMBER().getSymbol(), axis.value)
            if length is None:
                return
            absolute = Absolute(axis, length)
            if self.run(lambda: put(absolute), keyword, locate) and scope is not None:
                self._note_inside(drawing[0], _span(element), (element,))
            return
        relation = placement.relation()
        keyword = (relation.direction() or relation.alignment()).start
        written = relation.gap().NUMBER().getSymbol() if relation.gap() is not None else None
        gap = self._length(written, "gap") if written is not None else None
        if written is not None and gap is None:
            return
        axis_placement = _axis_placement(relation, gap)
        prefix = placement.AXIS()
        if prefix is not None and prefix.getText()[0] != axis_placement.axis.value:
            self.errors.append(
                self.error(
                    f"'{keyword.text}' places on the {axis_placement.axis.value} axis;"
                    f" use '{axis_placement.axis.value}:'",
                    prefix.getSymbol(),
                )
            )
            return
        placed = self.run(lambda: put(axis_placement), relation.ID().getSymbol(), locate)
        if placed and scope is not None:
            self._note_inside(drawing[0], _span(element), (element, relation.ID().getSymbol()))
        elif placed and view is None:
            self.target_spans.setdefault(
                (element_id, axis_placement.target), _span(relation.ID().getSymbol())
            )
        if placed and gap is not None and gap.value == 0:
            zero = ZeroGap(element_id, axis_placement.target, _span(written))
            if scope is None:
                self.zero_gaps[view] = (*self.zero_gaps.get(view, ()), zero)
            else:
                self.inside_gaps[drawing[0]] = (*self.inside_gaps.get(drawing[0], ()), zero)

    def _note_inside(self, view: ViewId, span: SourceSpan, named) -> None:
        spans = self.inside_spans.setdefault(view, ViewSpans(self.spans[view.scope]))
        spans.placed.setdefault(ElementId(named[0].text), span)
        references = tuple((ElementId(token.text), _span(token)) for token in named)
        self.inside_spans[view] = replace(spans, references=(*spans.references, *references))

    def view(self, decl) -> None:
        kind = decl.viewKind().kind
        scope = decl.SCOPE().getSymbol() if decl.SCOPE() is not None else None
        view = self._add_view(kind, scope)
        placed: dict[ElementId, SourceSpan] = {}
        sides: dict[tuple[ElementId, ElementId], SourceSpan] = {}
        hidden: dict[ElementId, SourceSpan] = {}
        references: list[tuple[ElementId, SourceSpan]] = []
        if view is not None:
            self.view_spans[view] = ViewSpans(_span(scope or kind), placed, sides, hidden=hidden)

        def known(token) -> bool:
            references.append((ElementId(token.text), _span(token)))
            return self._known(token)

        for line in decl.viewLine():
            if line.viewPlacement() is not None:
                element = line.viewPlacement().ID().getSymbol()
                element_known = known(element)
                placed.setdefault(ElementId(element.text), _span(element))
                for placement in line.viewPlacement().placement():
                    relation = placement.relation()
                    target_known = relation is None or known(relation.ID().getSymbol())
                    if view is not None and element_known and target_known:
                        self._place(element, placement, view)
            elif line.viewHide() is not None:
                element = line.viewHide().ID().getSymbol()
                hidden.setdefault(ElementId(element.text), _span(element))
                if known(element) and view is not None:
                    self.run(lambda: self.model.hide(ElementId(element.text), view), element)
            else:
                arrow = line.viewSides()
                ends_known = [known(arrow.source), known(arrow.target)]
                sides.setdefault(
                    (ElementId(arrow.source.text), ElementId(arrow.target.text)), _arrow_span(arrow)
                )
                self._route_sides(arrow, view if all(ends_known) else None)
        if view is not None:
            self.view_spans[view] = replace(self.view_spans[view], references=tuple(references))

    def _add_view(self, kind, scope) -> ViewId | None:
        """None if it has an error, which is reported."""
        id = ElementId(scope.text) if scope is not None else None
        if scope is not None and kind.text == ViewKind.LANDSCAPE.value:
            self.errors.append(self.error(str(WrongScope(ViewKind.LANDSCAPE, id, None)), scope))
            return None
        scope_known = scope is None or self._known(scope)
        if not self.run(lambda: _ensure_view_kind(kind.text), kind) or not scope_known:
            return None
        if not self.run(lambda: self.model.add_view(kind.text, id), scope or kind):
            return None
        return ViewId(ViewKind(kind.text), id)

    def _known(self, token) -> bool:
        """Also counts the reference."""
        self.references[token.text] += 1
        return self.run(lambda: self.model.element(ElementId(token.text)), token)

    def _route_sides(self, decl, view: ViewId | None) -> None:
        """The line is checked even when ``view`` is None."""
        description = decl.STRING()
        if description is not None:
            reported = self.error("an arrow in a view takes no description", description.getSymbol())
            self.errors.append(replace(reported, hint="write the arrow outside the view"))
        valid = self.valid_attributes(decl) and self.valid_choices(decl)
        if view is None or not valid or description is not None:
            return
        attrs = _attributes(decl)
        sides = ArrowSides(_opt(Side, attrs.get("from")), _opt(Side, attrs.get("to")))
        source, target = ElementId(decl.source.text), ElementId(decl.target.text)
        self.run(
            lambda: self.model.route_sides(source, target, sides, view),
            decl.target,
            lambda error: decl.source
            if isinstance(error, ConflictingSides)
            else _end_of(decl, error),
        )

    def theme(self, decl) -> None:
        kind = decl.themeKind().kind
        if not decl.attribute():
            if self.run(lambda: _ensure_kind(kind.text), kind):
                self.errors.append(
                    self.error_at(
                        f"expected an attribute after 'theme {kind.text}'",
                        kind.line,
                        kind.column + len(kind.text),
                        1,
                    )
                )
            return
        if not self.valid_attributes(decl):
            return
        color = _attributes(decl)["color"]
        themed = self.run(
            lambda: self.model.define_theme(kind.text, Color.of(color)),
            kind,
            lambda error: _value_tokens(decl)["color"] if isinstance(error, InvalidColor) else None,
        )
        if themed:
            self.themed[ElementKind(kind.text)] = kind.line

    def relate(self, decl) -> None:
        source, target = decl.source, decl.target
        known = [self._known(end) for end in (source, target)]
        description = decl.STRING().getSymbol()
        valid = self.valid_text(description, Description)
        valid = self.valid_attributes(decl) and self.valid_choices(decl) and valid
        if not (all(known) and valid):
            return
        drawn = (
            ElementId(source.text),
            ElementId(target.text),
            Description(_unquote(description.text)),
        )
        attrs = _attributes(decl)
        related = self.run(
            lambda: self.model.relate(
                *drawn,
                technology=_opt(Technology, attrs.get("tech")),
                from_side=_opt(Side, attrs.get("from")),
                to_side=_opt(Side, attrs.get("to")),
            ),
            # Report a bad endpoint at its own token.
            target if source.text in self._declared_ids() else source,
            lambda error: _end_of(decl, error),
        )
        if related:
            self.drawn[drawn] = (description.text, source.line)
            self.relationship_spans.append(_arrow_span(decl))

    def _named(self, decl) -> tuple[ElementId, Name, dict[str, str]]:
        return (
            ElementId(decl.ID().getText()),
            Name(_unquote(decl.STRING().getText())),
            _attributes(decl),
        )

    def _person(self, decl, group: Name | None) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_person(
            element_id,
            name,
            _opt(Description, attrs.get("desc")),
            color=_opt(Color.of, attrs.get("color")),
            group=group,
        )

    def _system(self, decl, group: Name | None) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_system(
            element_id,
            name,
            _opt(Description, attrs.get("desc")),
            color=_opt(Color.of, attrs.get("color")),
            group=group,
        )

    def _container(self, decl, system: ElementId | None) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_container(
            element_id,
            name,
            system=system,
            technology=_opt(Technology, attrs.get("tech")),
            description=_opt(Description, attrs.get("desc")),
            shape=ContainerShape(attrs.get("shape", "box")),
            color=_opt(Color.of, attrs.get("color")),
        )

    def _component(self, decl, container: ElementId) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_component(
            element_id,
            name,
            container=container,
            technology=_opt(Technology, attrs.get("tech")),
            description=_opt(Description, attrs.get("desc")),
            color=_opt(Color.of, attrs.get("color")),
        )


def _declarations(tree, group_of) -> list[tuple[object, ElementId | Name | None]]:
    """In source order, each with the element whose block it is in, or ``group_of`` its group."""
    out: list[tuple[object, ElementId | Name | None]] = []

    def add(decl, parent: ElementId | Name | None) -> None:
        out.append((decl, parent))
        own = ElementId(decl.ID().getText())
        if isinstance(decl, VellumParser.SystemDeclContext):
            for container in decl.containerDecl():
                add(container, own)
        elif isinstance(decl, VellumParser.ContainerDeclContext):
            out.extend((component, own) for component in decl.componentDecl())

    for statement in tree.statement():
        decl = statement.personDecl() or statement.containerDecl() or statement.systemDecl()
        if decl is not None:
            add(decl, None)
        elif statement.groupDecl() is not None:
            name = group_of(statement.groupDecl())
            for member in statement.groupDecl().getChildren():
                if isinstance(member, (VellumParser.PersonDeclContext, VellumParser.SystemDeclContext)):
                    add(member, name)
    return out


def _relationships(ctx) -> list:
    """In source order, those inside blocks too."""
    found = []
    for child in ctx.getChildren():
        if isinstance(child, VellumParser.RelationshipDeclContext):
            found.append(child)
        elif isinstance(child, _HOLDS_ARROWS):
            found.extend(_relationships(child))
    return found


class AntlrModelSourceParser:
    def parse(self, source: str) -> ParsedDiagram:
        lexer_listener = CollectingErrorListener(source)
        listener = CollectingErrorListener(source)
        # A byte-order mark at the start is read as a space, so columns still count it.
        lexer = VellumLexer(InputStream(" " + source[1:] if source.startswith("\ufeff") else source))
        lexer.removeErrorListeners()
        lexer.addErrorListener(lexer_listener)
        stream = CommonTokenStream(lexer)
        stream.fill()
        parser = VellumParser(stream)
        parser.removeErrorListeners()
        parser.addErrorListener(listener)
        lexer_errors, comments = hide_foreign_comments(source, lexer_listener.errors, stream)
        mark_relationship_sources(stream)
        mark_view_scopes(stream)
        mark_view_lines(stream)
        mark_block_placements(stream)
        parser._errHandler = StatementRecovery(lexer_errors, stream)
        tree = parser.diagram()
        if lexer_errors or listener.errors:
            raise SourceError(tuple(one_per_statement(lexer_errors, listener.errors, stream, comments)))

        views = [s.viewDecl() for s in tree.statement() if s.viewDecl() is not None]
        translator = _Translator(source)
        translator.escapes(stream)
        for statement in tree.statement():
            if statement.themeDecl() is not None:
                translator.theme(statement.themeDecl())
        declarations = _declarations(tree, translator.group)
        for decl, parent in declarations:
            translator.declare(decl, parent)
        for decl, _ in declarations:
            translator.place(decl)
        for decl, _ in declarations:
            if isinstance(decl, (VellumParser.SystemDeclContext, VellumParser.ContainerDeclContext)):
                for line in decl.blockPlacement():
                    translator.place_inside(ElementId(decl.ID().getText()), line)
        for arrow in _relationships(tree):
            translator.relate(arrow)
        for view in views:
            translator.view(view)
        if translator.errors:
            errors, notes = blame_declarations(
                translator.errors,
                translator.unknown,
                {id.value: span for id, span in translator.spans.items()},
                translator.references,
                source,
            )
            raise SourceError(tuple(errors), tuple(notes))
        return ParsedDiagram(
            translator.model,
            translator.spans,
            source,
            tuple(translator.relationship_spans),
            tuple(translator.warnings),
            view_spans=translator.view_spans,
            inside_spans=translator.inside_spans,
            inside_gaps=translator.inside_gaps,
            zero_gaps=translator.zero_gaps,
            target_spans=translator.target_spans,
            group_spans=translator.group_spans,
        )

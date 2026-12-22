"""``ModelSourceParser`` adapter: ANTLR parse tree -> C4Model (Language -> Model)."""

from __future__ import annotations

from collections import Counter

from antlr4 import CommonTokenStream, InputStream

from vellum.adapters.antlr.diagnostics import either, snippet, suggest
from vellum.adapters.antlr.errors import CollectingErrorListener
from vellum.adapters.antlr.generated.VellumLexer import VellumLexer
from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.recovery import (
    StatementRecovery,
    hide_foreign_comments,
    mark_relationship_sources,
    one_per_statement,
)
from vellum.adapters.antlr.misspelt import UnknownReference, blame_declarations
from vellum.adapters.antlr.vocabulary import ATTRIBUTES, CHOICES
from vellum.application.dto import ParsedDiagram, SourceError, SourceSpan, DiagramError
from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import (
    DuplicateElement,
    InvalidColor,
    ModelError,
    UnknownElement,
    UnknownTheme,
)
from vellum.domain.model.values import (
    Absolute,
    Aligned,
    Alignment,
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
)

# What the language calls an enum's values, where that differs from the attribute name.
_CHOICE_WORDS = {Side: "side"}

DEFAULT_GAP = 100.0
MAX_GAP = 10000.0


def _unquote(token_text: str) -> str:
    body = token_text[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


def _value(ctx) -> str:
    text = ctx.getText()
    return _unquote(text) if ctx.STRING() is not None else text


def _attributes(decl) -> dict[str, str]:
    if isinstance(
        decl,
        (VellumParser.SystemDeclContext, VellumParser.RelationshipDeclContext, VellumParser.ThemeDeclContext),
    ):
        attributes = decl.attribute()
    else:
        attributes = [p.attribute() for p in decl.property_() if p.attribute() is not None]
    return {a.ID().getText(): _value(a.value()) for a in attributes}


def _attribute_contexts(decl) -> list:
    if isinstance(decl, (VellumParser.PersonDeclContext, VellumParser.ContainerDeclContext)):
        return [p.attribute() for p in decl.property_() if p.attribute() is not None]
    return list(decl.attribute())


def _value_tokens(decl) -> dict[str, object]:
    """The first token of each attribute value, by attribute name."""
    return {a.ID().getText(): a.value().start for a in _attribute_contexts(decl)}


def _opt(cls, value: str | None):
    return cls(value) if value is not None else None


def _axis_placement(relation) -> AxisPlacement:
    target = ElementId(relation.ID().getText())
    if relation.direction() is not None:
        gap = relation.gap()
        length = float(gap.NUMBER().getText()) if gap is not None else DEFAULT_GAP
        return Directional(Direction(relation.direction().getText()), target, Length(length))
    return Aligned(Alignment(relation.alignment().getText()), target)


def _ensure_kind(kind: str) -> None:
    if kind not in {k.value for k in ElementKind}:
        raise UnknownTheme(kind)


class _Translator:
    """Language -> Model: walks the parse tree and builds the aggregate."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.model = C4Model()
        self.spans: dict[ElementId, SourceSpan] = {}
        self.relationship_spans: list[SourceSpan] = []
        self.errors: list[DiagramError] = []
        self.unknown: list[UnknownReference] = []
        self.references: Counter[str] = Counter()
        self.failed: set[int] = set()
        self.failed_ids: set[str] = set()

    def run(self, step, token, locate=None) -> bool:
        """Apply one translation step. A model error is reported at the token
        ``locate(error)`` returns, else at ``token``."""
        try:
            step()
        except ModelError as error:
            if isinstance(error, UnknownElement) and error.element_id.value in self.failed_ids:
                return False
            if locate is not None:
                token = locate(error) or token
            suggestion = suggestion_line = None
            if isinstance(error, UnknownElement):
                suggestion = suggest(error.element_id.value, self._declared_ids())
                if suggestion is not None:
                    suggestion_line = self.spans[ElementId(suggestion)].line
            elif isinstance(error, UnknownTheme):
                suggestion = suggest(error.kind, [k.value for k in ElementKind])
            message = str(error)
            if isinstance(error, DuplicateElement):
                message = f"{message} on line {self.spans[error.element_id].line}"
            reported = self.error(message, token, suggestion, suggestion_line)
            self.errors.append(reported)
            if isinstance(error, UnknownElement):
                self.unknown.append(UnknownReference(error.element_id.value, reported))
            return False
        return True

    def valid_attributes(self, decl) -> bool:
        """Report every attribute name the declaration kind does not accept,
        and every repeated one."""
        kind, allowed = ATTRIBUTES[type(decl)]
        ok = True
        seen: set[str] = set()
        for attribute in _attribute_contexts(decl):
            name = attribute.ID().getText()
            if name not in allowed:
                self.errors.append(
                    self.error(
                        f"a {kind} has no '{name}'; expected {either(allowed)}",
                        attribute.ID().getSymbol(),
                        suggest(name, allowed),
                    )
                )
                ok = False
            elif name in seen:
                self.errors.append(
                    self.error(f"duplicate attribute '{name}'", attribute.ID().getSymbol())
                )
                ok = False
            seen.add(name)
        return ok

    def valid_choices(self, decl) -> bool:
        """Report every enum-valued attribute whose value is not allowed."""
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
        line, col = token.line, token.column + 1
        length = len(token.text)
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
        return [e.id.value for e in (*m.persons, *m.systems, *m.containers)]

    def declare(self, decl, system: ElementId | None) -> None:
        token = decl.ID().getSymbol()
        if isinstance(decl, VellumParser.PersonDeclContext):
            step = lambda: self._person(decl)  # noqa: E731
        elif isinstance(decl, VellumParser.SystemDeclContext):
            step = lambda: self._system(decl)  # noqa: E731
        else:
            step = lambda: self._container(decl, system)  # noqa: E731
        if not (self.valid_attributes(decl) and self.valid_choices(decl)):
            self._failed(decl)
            return
        values = _value_tokens(decl)

        def locate(error: ModelError):
            return values.get("color") if isinstance(error, InvalidColor) else None

        if self.run(step, token, locate):
            self.spans[ElementId(token.text)] = SourceSpan(
                token.line, token.column, len(token.text)
            )
        else:
            self._failed(decl)

    def _failed(self, decl) -> None:
        self.failed.add(id(decl))
        if decl.ID().getText() not in self._declared_ids():
            self.failed_ids.add(decl.ID().getText())

    def place(self, decl) -> None:
        if isinstance(decl, VellumParser.SystemDeclContext) or id(decl) in self.failed:
            return
        element_id = ElementId(decl.ID().getText())
        for prop in decl.property_():
            placement = prop.placement()
            if placement is None:
                continue
            if placement.NUMBER() is not None:
                axis = Axis(placement.AXIS().getText()[0])
                absolute = Absolute(axis, Length(float(placement.NUMBER().getText())))
                self.run(
                    lambda: self.model.place(element_id, absolute),
                    placement.AXIS().getSymbol(),
                )
                continue
            relation = placement.relation()
            self.references[relation.ID().getText()] += 1
            axis_placement = _axis_placement(relation)
            gap = relation.gap()
            if gap is not None and float(gap.NUMBER().getText()) > MAX_GAP:
                self.errors.append(
                    self.error(f"gap must be at most {MAX_GAP:g}", gap.NUMBER().getSymbol())
                )
                continue
            prefix = placement.AXIS()
            if prefix is not None and prefix.getText()[0] != axis_placement.axis.value:
                keyword = (relation.direction() or relation.alignment()).getText()
                self.errors.append(
                    self.error(
                        f"'{keyword}' places on the {axis_placement.axis.value} axis;"
                        f" use '{axis_placement.axis.value}:'",
                        prefix.getSymbol(),
                    )
                )
                continue
            self.run(
                lambda: self.model.place(element_id, axis_placement),
                relation.ID().getSymbol(),
            )

    def theme(self, decl) -> None:
        if not self.valid_attributes(decl):
            return
        kind = decl.themeKind().kind
        color = _attributes(decl).get("color")
        if color is not None:
            self.run(
                lambda: self.model.define_theme(kind.text, Color(color)),
                kind,
                lambda error: _value_tokens(decl)["color"] if isinstance(error, InvalidColor) else None,
            )
        else:
            self.run(lambda: _ensure_kind(kind.text), kind)

    def relate(self, decl) -> None:
        source, target = decl.source, decl.target
        self.references.update((source.text, target.text))
        known = [
            self.run(lambda end=end: self.model.element(ElementId(end.text)), end)
            for end in (source, target)
        ]
        valid = self.valid_attributes(decl) and self.valid_choices(decl)
        if not (all(known) and valid):
            return
        attrs = _attributes(decl)
        related = self.run(
            lambda: self.model.relate(
                ElementId(source.text),
                ElementId(target.text),
                Description(_unquote(decl.STRING().getText())),
                technology=_opt(Technology, attrs.get("tech")),
                from_side=_opt(Side, attrs.get("from")),
                to_side=_opt(Side, attrs.get("to")),
            ),
            # Report a bad endpoint at its own token.
            target if source.text in self._declared_ids() else source,
            lambda error: {source.text: source, target.text: target}.get(
                getattr(getattr(error, "element_id", None), "value", None)
            ),
        )
        if related:
            end = target.column + len(target.text) if target.line == source.line else None
            length = end - source.column if end is not None else len(source.text)
            self.relationship_spans.append(SourceSpan(source.line, source.column, length))

    def _named(self, decl) -> tuple[ElementId, Name, dict[str, str]]:
        return (
            ElementId(decl.ID().getText()),
            Name(_unquote(decl.STRING().getText())),
            _attributes(decl),
        )

    def _person(self, decl) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_person(
            element_id,
            name,
            _opt(Description, attrs.get("desc")),
            color=_opt(Color, attrs.get("color")),
        )

    def _system(self, decl) -> None:
        element_id, name, attrs = self._named(decl)
        self.model.add_system(
            element_id,
            name,
            _opt(Description, attrs.get("desc")),
            color=_opt(Color, attrs.get("color")),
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
            color=_opt(Color, attrs.get("color")),
        )


def _declarations(tree) -> list[tuple[object, ElementId | None]]:
    """Every declaration in source order, with the system that encloses it."""
    out: list[tuple[object, ElementId | None]] = []
    for statement in tree.statement():
        decl = statement.personDecl() or statement.containerDecl() or statement.systemDecl()
        if decl is None:
            continue
        out.append((decl, None))
        if isinstance(decl, VellumParser.SystemDeclContext):
            system = ElementId(decl.ID().getText())
            out.extend((member, system) for member in decl.containerDecl())
    return out


class AntlrModelSourceParser:
    def parse(self, source: str) -> ParsedDiagram:
        lexer_listener = CollectingErrorListener(source)
        listener = CollectingErrorListener(source)
        lexer = VellumLexer(InputStream(source))
        lexer.removeErrorListeners()
        lexer.addErrorListener(lexer_listener)
        stream = CommonTokenStream(lexer)
        stream.fill()
        parser = VellumParser(stream)
        parser.removeErrorListeners()
        parser.addErrorListener(listener)
        lexer_errors, comments = hide_foreign_comments(source, lexer_listener.errors, stream)
        mark_relationship_sources(stream)
        parser._errHandler = StatementRecovery(lexer_errors)
        tree = parser.diagram()
        if lexer_errors or listener.errors:
            raise SourceError(tuple(one_per_statement(lexer_errors, listener.errors, stream, comments)))

        translator = _Translator(source)
        for statement in tree.statement():
            if statement.themeDecl() is not None:
                translator.theme(statement.themeDecl())
        declarations = _declarations(tree)
        for decl, system in declarations:
            translator.declare(decl, system)
        for decl, _ in declarations:
            translator.place(decl)
        for statement in tree.statement():
            if statement.relationshipDecl() is not None:
                translator.relate(statement.relationshipDecl())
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
            translator.model, translator.spans, source, tuple(translator.relationship_spans)
        )

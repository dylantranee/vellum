"""``ModelSourceParser`` adapter: ANTLR parse tree -> C4Model (Language -> Model)."""

from __future__ import annotations

from antlr4 import CommonTokenStream, InputStream

from vd.adapters.antlr.generated.VDLexer import VDLexer
from vd.adapters.antlr.generated.VDParser import VDParser
from vd.application.dto import ParsedDiagram, SourceError, SourceSpan, VDError
from vd.domain.model.c4model import C4Model
from vd.domain.model.errors import ModelError
from vd.domain.model.values import (
    ContainerShape,
    Description,
    ElementId,
    Name,
    Technology,
)


def _unquote(token_text: str) -> str:
    body = token_text[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


def _value(ctx) -> str:
    text = ctx.getText()
    return _unquote(text) if ctx.STRING() is not None else text


def _attributes(decl) -> dict[str, str]:
    return {a.ID().getText(): _value(a.value()) for a in decl.attribute()}


def _opt(cls, value: str | None):
    return cls(value) if value is not None else None


class _Translator:
    """Language -> Model: walks the parse tree and builds the aggregate."""

    def __init__(self) -> None:
        self.model = C4Model()
        self.spans: dict[ElementId, SourceSpan] = {}
        self.errors: list[VDError] = []

    def run(self, step, decl, token) -> None:
        """Apply one translation step; a model error is reported at ``token``."""
        try:
            step(decl)
        except ModelError as error:
            self.errors.append(VDError(str(error), token.line, token.column + 1))

    def _declare(self, decl) -> tuple[ElementId, Name, dict[str, str]]:
        token = decl.ID().getSymbol()
        element_id = ElementId(token.text)
        self.spans.setdefault(element_id, SourceSpan(token.line, token.column, len(token.text)))
        return element_id, Name(_unquote(decl.STRING().getText())), _attributes(decl)

    def person(self, decl) -> None:
        element_id, name, attrs = self._declare(decl)
        self.model.add_person(element_id, name, _opt(Description, attrs.get("desc")))

    def container(self, decl) -> None:
        element_id, name, attrs = self._declare(decl)
        self.model.add_container(
            element_id,
            name,
            technology=_opt(Technology, attrs.get("tech")),
            description=_opt(Description, attrs.get("desc")),
            shape=ContainerShape(attrs.get("shape", "box")),
        )


class AntlrModelSourceParser:
    def parse(self, source: str) -> ParsedDiagram:
        lexer = VDLexer(InputStream(source))
        parser = VDParser(CommonTokenStream(lexer))
        tree = parser.diagram()

        translator = _Translator()
        for statement in tree.statement():
            if statement.personDecl() is not None:
                decl, step = statement.personDecl(), translator.person
            else:
                decl, step = statement.containerDecl(), translator.container
            translator.run(step, decl, decl.ID().getSymbol())
        if translator.errors:
            raise SourceError(tuple(translator.errors))
        return ParsedDiagram(translator.model, translator.spans, source)

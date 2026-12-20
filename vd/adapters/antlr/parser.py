"""``ModelSourceParser`` adapter: ANTLR parse tree -> C4Model (Language -> Model)."""

from __future__ import annotations

from antlr4 import CommonTokenStream, InputStream

from vd.adapters.antlr.generated.VDLexer import VDLexer
from vd.adapters.antlr.generated.VDParser import VDParser
from vd.application.dto import ParsedDiagram, SourceSpan
from vd.domain.model.c4model import C4Model
from vd.domain.model.values import Description, ElementId, Name


def _unquote(token_text: str) -> str:
    body = token_text[1:-1]
    return body.replace('\\"', '"').replace("\\\\", "\\")


class AntlrModelSourceParser:
    def parse(self, source: str) -> ParsedDiagram:
        lexer = VDLexer(InputStream(source))
        parser = VDParser(CommonTokenStream(lexer))
        tree = parser.diagram()

        model = C4Model()
        spans: dict[ElementId, SourceSpan] = {}
        for statement in tree.statement():
            decl = statement.personDecl()
            id_token = decl.ID().getSymbol()
            element_id = ElementId(id_token.text)
            attrs = {a.ID().getText(): _unquote(a.STRING().getText()) for a in decl.attribute()}
            desc = attrs.get("desc")
            model.add_person(
                element_id,
                Name(_unquote(decl.STRING().getText())),
                Description(desc) if desc is not None else None,
            )
            spans[element_id] = SourceSpan(id_token.line, id_token.column, len(id_token.text))
        return ParsedDiagram(model, spans, source)

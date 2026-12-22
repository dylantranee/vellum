"""``LanguageCatalog`` adapter: the language's vocabulary, read from the
generated parser, the parser's attribute tables and the domain's enums, so no
word is written out twice."""

from __future__ import annotations

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.vocabulary import (
    ATTRIBUTES,
    AXIS_EXAMPLES,
    CHOICES,
    EXAMPLES,
    GAP_EXAMPLE,
    RELATIONSHIP,
    VIEW_SIDES,
)
from vellum.application.dto import (
    AttributeReference,
    BlockReference,
    LanguageReference,
    PlacementReference,
    ViewReference,
)
from vellum.domain.model.values import Alignment, Axis, Direction, ElementKind, ViewKind

_LITERALS = {name.strip("'") for name in VellumParser.literalNames}


def _literal(text: str) -> str:
    """``text`` as the grammar spells it; fails loudly if the grammar dropped it."""
    if text not in _LITERALS:
        raise LookupError(f"the grammar has no literal '{text}'")
    return text


def _attributes(context, names: tuple[str, ...]) -> tuple[AttributeReference, ...]:
    choices = CHOICES.get(context, {})
    examples = EXAMPLES.get(context, {})
    return tuple(
        AttributeReference(
            name,
            tuple(e.value for e in choices[name]) if name in choices else None,
            examples.get(name),
        )
        for name in names
    )


def _has_rule(context, rule: str) -> bool:
    """Whether the generated ``context`` has a child accessor for ``rule``
    (ANTLR appends ``_`` to names that clash with Python builtins)."""
    return hasattr(context, rule) or hasattr(context, f"{rule}_")


def _rule_name(context) -> str:
    name = context.__name__.removesuffix("Context")
    return name[0].lower() + name[1:]


def _blocks() -> BlockReference:
    holds = {
        kind: tuple(inner for other, (inner, _) in ATTRIBUTES.items() if _has_rule(context, _rule_name(other)))
        for context, (kind, _) in ATTRIBUTES.items()
    }
    return BlockReference(
        open=_literal("{"),
        close=_literal("}"),
        holds={kind: inner for kind, inner in holds.items() if inner},
    )


class AntlrLanguageCatalog:
    def describe(self) -> LanguageReference:
        kinds = [kind for kind, _ in ATTRIBUTES.values()]
        return LanguageReference(
            statements=tuple(_literal(k) for k in kinds if k != RELATIONSHIP),
            attributes={
                kind: _attributes(context, names) for context, (kind, names) in ATTRIBUTES.items()
            },
            placement=PlacementReference(
                directions=tuple(_literal(d.value) for d in Direction),
                alignments=tuple(_literal(a.value) for a in Alignment),
                gap=_literal("gap"),
                axes=tuple(a.value for a in Axis),
                gap_example=GAP_EXAMPLE,
                axis_examples=AXIS_EXAMPLES,
                statements=tuple(
                    kind for context, (kind, _) in ATTRIBUTES.items() if _has_rule(context, "property")
                ),
            ),
            relationship_arrow=_literal("->"),
            theme_targets=tuple(_literal(k.value) for k in ElementKind),
            blocks=_blocks(),
            nested=tuple(
                kind
                for context, (kind, _) in ATTRIBUTES.items()
                if not _has_rule(VellumParser.StatementContext, _rule_name(context))
            ),
            views=ViewReference(
                keyword=_literal("view"),
                kinds={
                    kind.value: _literal(kind.scope_kind.value) if kind.scope_kind else None
                    for kind in ViewKind
                },
                hide=_literal("hide"),
                sides=_attributes(VellumParser.ViewSidesContext, VIEW_SIDES),
            ),
        )

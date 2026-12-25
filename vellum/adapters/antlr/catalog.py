"""Read from the generated parser, its attribute tables and the domain's enums, so no
word is written out twice."""

from __future__ import annotations

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.adapters.antlr.vocabulary import (
    ATTRIBUTES,
    AXIS_EXAMPLES,
    BLOCK_MATTERS,
    CHOICES,
    COORDINATE_EXAMPLES,
    EXAMPLES,
    GAP_EXAMPLE,
    HIDE_EXAMPLE,
    NAMES,
    PLURALS,
    RELATIONSHIP,
    VIEW_EXAMPLES,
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
    if text not in _LITERALS:
        raise LookupError(f"the grammar has no literal '{text}'")
    return text


def _attributes(context, names: tuple[str, ...]) -> tuple[AttributeReference, ...]:
    choices = CHOICES.get(context, {})
    examples = EXAMPLES.get(context, {})
    return tuple(
        AttributeReference(
            name,
            tuple(e.value for e in choices[name]) if name in choices else NAMES.get(name),
            examples.get(name),
        )
        for name in names
    )


def _has_rule(context, rule: str) -> bool:
    """ANTLR appends ``_`` to names that clash with Python builtins."""
    return hasattr(context, rule) or hasattr(context, f"{rule}_")


def _rule_name(context) -> str:
    name = context.__name__.removesuffix("Context")
    return name[0].lower() + name[1:]


def _blocks() -> BlockReference:
    holds = {
        kind: tuple(
            inner
            for other, (inner, _) in ATTRIBUTES.items()
            if inner != RELATIONSHIP and _has_rule(context, _rule_name(other))
        )
        for context, (kind, _) in ATTRIBUTES.items()
    }
    return BlockReference(
        open=_literal("{"),
        close=_literal("}"),
        holds={kind: inner for kind, inner in holds.items() if inner},
    )


def _forms(blocks: BlockReference) -> dict[str, tuple[str, ...]]:
    person = ElementKind.PERSON.value
    forms = {
        "theme": (f"theme {person} color={EXAMPLES[VellumParser.ThemeDeclContext]['color']}",),
        RELATIONSHIP: (f'a {_literal("->")} b "Description"',),
    }
    for context, (kind, _) in ATTRIBUTES.items():
        if kind in forms:
            continue
        head = f'{kind} id "Name"' if hasattr(context, "ID") else f'{kind} "Name"'
        held = " and ".join(PLURALS.get(inner, f"{inner}s") for inner in blocks.holds.get(kind, ()))
        block = f"{head} {blocks.open} {held} {blocks.close}"
        forms[kind] = (head, block) if kind in BLOCK_MATTERS else (block if held else head,)
    return {kind: forms[kind] for kind, _ in ATTRIBUTES.values()}


class AntlrLanguageCatalog:
    def describe(self) -> LanguageReference:
        kinds = [kind for kind, _ in ATTRIBUTES.values()]
        blocks = _blocks()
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
                coordinate_examples=COORDINATE_EXAMPLES,
                statements=tuple(
                    kind for context, (kind, _) in ATTRIBUTES.items() if _has_rule(context, "property")
                ),
            ),
            relationship_arrow=_literal("->"),
            theme_targets=tuple(_literal(k.value) for k in ElementKind),
            blocks=blocks,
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
                forms=(
                    *(f"view {kind.value} {VIEW_EXAMPLES[kind]}".rstrip() for kind in ViewKind),
                    HIDE_EXAMPLE,
                ),
            ),
            forms=_forms(blocks),
        )

import re
from pathlib import Path

import pytest

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import AttributeReference, SourceError

ROOT = Path(__file__).parents[3]
GRAMMAR = (ROOT / "vellum" / "adapters" / "antlr" / "Vellum.g4").read_text(encoding="utf-8")
LANGUAGE_DOC = (ROOT / "docs" / "language.md").read_text(encoding="utf-8")

REFERENCE = AntlrLanguageCatalog().describe()

PRELUDE = 'person a "A"\nperson b "B"\n'


def _rule_literals(rule: str) -> list[str]:
    body = re.search(rf"^{rule}\s*:(.*?);", GRAMMAR, re.S | re.M).group(1)
    return re.findall(r"'([^']*)'", body)


def _value(attribute: AttributeReference) -> str:
    if attribute.choices:
        return attribute.choices[-1]
    return "#123456" if attribute.name == "color" else '"text"'


def _inside(kind: str, text: str) -> str:
    """``text`` in the braces that a nested ``kind`` stands in."""
    if kind == "component":
        text = f'container outer "Outer" {{ {text} }}'
    return f'system whole "Whole" {{ {text} }}\n'


def _source(kind: str, attribute: str) -> str:
    if kind == "relationship":
        return f'{PRELUDE}a -> b "uses" {attribute}\n'
    if kind == "theme":
        return f"theme person {attribute}\n"
    if kind in REFERENCE.nested:
        return _inside(kind, f'{kind} c "C" {attribute}')
    return f'{PRELUDE}{kind} c "C" {attribute}\n'


def test_container_attributes_include_shape_with_its_choices():
    shape = next(a for a in REFERENCE.attributes["container"] if a.name == "shape")

    assert shape.choices == ("box", "terminal", "browser", "database")


def test_statements_are_the_declaration_keywords():
    assert set(REFERENCE.statements) == {"person", "container", "component", "system", "group", "theme"}


def test_placement_words_match_the_grammar():
    assert sorted(REFERENCE.placement.directions) == sorted(_rule_literals("direction"))
    assert REFERENCE.placement.gap == "gap"


def test_relationship_arrow_and_theme_targets():
    assert REFERENCE.relationship_arrow == "->"
    assert REFERENCE.theme_targets == ("person", "system", "container", "component")


@pytest.mark.parametrize(
    "kind, attribute",
    [(kind, a) for kind, attrs in REFERENCE.attributes.items() for a in attrs],
    ids=lambda v: v if isinstance(v, str) else v.name,
)
def test_every_listed_attribute_parses(kind, attribute):
    AntlrModelSourceParser().parse(_source(kind, f"{attribute.name}={_value(attribute)}"))


@pytest.mark.parametrize("kind", [kind for kind, attrs in REFERENCE.attributes.items() if attrs])
def test_an_attribute_the_catalog_does_not_list_is_rejected(kind):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(_source(kind, 'unlisted="x"'))

    assert f"has no 'unlisted'; expected " in caught.value.errors[0].message


def test_the_language_doc_mentions_every_word_in_the_reference():
    words = {
        *REFERENCE.statements,
        *REFERENCE.theme_targets,
        *(a.name for attrs in REFERENCE.attributes.values() for a in attrs),
        *(c for attrs in REFERENCE.attributes.values() for a in attrs for c in a.choices or ()),
        *REFERENCE.placement.directions,
        REFERENCE.placement.gap,
        REFERENCE.relationship_arrow,
    }

    def mentioned(word: str) -> bool:
        return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", LANGUAGE_DOC) is not None

    missing = sorted(w for w in words if not mentioned(w))
    assert missing == []


# The playground's templates and completions need to know which statements hold
# a block of others and which take placement; both come from the grammar.
def test_blocks_say_which_statements_hold_others_and_in_which_braces():
    assert REFERENCE.blocks.holds == {
        "group": ("person", "system"),
        "system": ("container",),
        "container": ("component",),
    }
    assert (REFERENCE.blocks.open, REFERENCE.blocks.close) == ("{", "}")


def test_a_container_and_a_component_only_stand_inside_a_block():
    assert REFERENCE.nested == ("container", "component")


def test_placement_lists_the_statements_that_take_it():
    assert REFERENCE.placement.statements == ("person", "container", "component", "system")


def test_a_listed_block_parses_with_its_braces():
    blocks = REFERENCE.blocks
    for outer, inner in blocks.holds.items():
        head = outer if outer == "group" else f"{outer} s"
        source = f'{head} "S" {blocks.open}\n  {inner[0]} c "C"\n{blocks.close}\n'
        AntlrModelSourceParser().parse(_inside(outer, source) if outer in REFERENCE.nested else source)


def test_each_kind_has_the_form_it_is_written_in():
    assert REFERENCE.forms == {
        "person": ('person id "Name"',),
        "container": ('container id "Name" { components }',),
        "component": ('component id "Name"',),
        "system": ('system id "Name"', 'system id "Name" { containers }'),
        "group": ('group "Name" { people and systems }',),
        "theme": ("theme person color=green",),
        "relationship": ('a -> b "Description"',),
    }


@pytest.mark.parametrize(
    "kind, written", [(kind, form) for kind, forms in REFERENCE.forms.items() for form in forms]
)
def test_each_form_parses_with_an_empty_block(kind, written):
    form = re.sub(r"\{ .* \}", "{ }", written)
    source = _inside(kind, form) if kind in REFERENCE.nested else f"{form}\n"

    AntlrModelSourceParser().parse(PRELUDE + source if kind == "relationship" else source)

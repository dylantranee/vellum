import re
from pathlib import Path

import pytest

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog

REFERENCE = AntlrLanguageCatalog().describe()

PRELUDE = 'person a "A"\nperson b "B"\nperson tui "TUI"\n'

EXAMPLES = [
    ("person", "desc", '"Tracks manga and chats."'),
    ("person", "color", "#3b7a1e"),
    ("container", "desc", '"Serves the REST API."'),
    ("container", "tech", '"Go, Gin"'),
    ("container", "color", "#2f62b8"),
    ("component", "desc", '"Records reading progress."'),
    ("component", "tech", '"Gin, SQLite"'),
    ("component", "color", "#2f62b8"),
    ("system", "desc", '"Stores the manga catalog."'),
    ("system", "color", "#2f62b8"),
    ("theme", "color", "green"),
    ("relationship", "tech", '"HTTP"'),
]


def _source(kind: str, tail: str) -> str:
    if kind == "relationship":
        return f'{PRELUDE}a -> b "uses" {tail}\n'
    if kind == "theme":
        return f"theme person {tail}\n"
    if kind == "component":
        return f'{PRELUDE}system whole "Whole" {{ container api "API" {{ component c "C" {tail} }} }}\n'
    if kind == "container":
        return f'{PRELUDE}system whole "Whole" {{ container c "C" {tail} }}\n'
    return f'{PRELUDE}{kind} c "C" {tail}\n'


def _example(kind: str, name: str) -> str | None:
    return next(a.example for a in REFERENCE.attributes[kind] if a.name == name)


@pytest.mark.parametrize("kind, name, expected", EXAMPLES, ids=lambda v: v if " " not in v else "")
def test_each_attribute_example_is_the_listed_value_and_compiles(compile_diagram, kind, name, expected):
    example = _example(kind, name)

    assert example == expected
    assert compile_diagram.execute(_source(kind, f"{name}={example}")).errors == ()


def test_every_attribute_that_takes_more_than_its_choices_has_an_example():
    missing = [
        f"{kind}.{a.name}"
        for kind, attrs in REFERENCE.attributes.items()
        for a in attrs
        if (a.example is None) != (a.name in ("shape", "from", "to"))
    ]

    assert missing == []


def test_placement_examples_are_the_mangahub_values_and_compile(compile_diagram):
    placement = REFERENCE.placement
    direction = placement.directions[placement.directions.index("right-of")]

    assert placement.gap_example == "230"
    assert placement.axis_examples == ("right-of tui", "below tui")

    gap = f"{direction} tui {placement.gap}={placement.gap_example}"
    axes = " ".join(placement.axis_examples)
    for tail in (gap, axes):
        assert compile_diagram.execute(_source("container", tail)).errors == ()


LANGUAGE_DOC = (Path(__file__).parents[3] / "docs" / "language.md").read_text(encoding="utf-8")
FIRST, *OTHERS = re.findall(r"^```\n(.*?)^```", LANGUAGE_DOC, re.S | re.M)


@pytest.mark.parametrize("block", [FIRST, *OTHERS], ids=lambda b: b.split("\n", 1)[0])
def test_every_example_in_the_docs_draws_without_a_warning(compile_diagram, block):
    declares = re.search(r"^\s*(person|system) ", block, re.M)
    source = block if declares else f"{FIRST}\n{block}"

    result = compile_diagram.execute(source)

    assert (result.errors, result.warnings) == ((), ())


def test_the_docs_name_every_word_that_cannot_be_an_id(compile_diagram):
    listed = re.search(r"These words cannot be ids: (.*?)\.", LANGUAGE_DOC, re.S).group(1)
    words = set(re.findall(r"`([a-z]+)`", LANGUAGE_DOC)) | set(re.findall(r"`([a-z]+)`", listed))

    refused = {w for w in words if compile_diagram.execute(f'person {w} "A"\n').errors}

    assert set(re.findall(r"`([a-z]+)`", listed)) == refused

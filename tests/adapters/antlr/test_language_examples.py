"""The Syntax panel shows an example value after each free-form attribute. The
examples come from the catalog, so each one must still compile: a source that
uses it goes through the real use case with no errors."""

import pytest

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog

REFERENCE = AntlrLanguageCatalog().describe()

# Every declared id the sources below refer to.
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
    ("theme", "color", "#2f62b8"),
    ("relationship", "tech", '"HTTP"'),
]


def _source(kind: str, tail: str) -> str:
    if kind == "relationship":
        return f'{PRELUDE}a -> b "uses" {tail}\n'
    if kind == "theme":
        return f"theme person {tail}\n"
    if kind == "component":
        return f'{PRELUDE}container api "API" {{ component c "C" {tail} }}\nview components api\n'
    return f'{PRELUDE}{kind} c "C" {tail}\n'


def _example(kind: str, name: str) -> str | None:
    return next(a.example for a in REFERENCE.attributes[kind] if a.name == name)


@pytest.mark.parametrize("kind, name, expected", EXAMPLES, ids=lambda v: v if " " not in v else "")
def test_each_attribute_example_is_the_mangahub_value_and_compiles(compile_diagram, kind, name, expected):
    example = _example(kind, name)

    assert example == expected
    assert compile_diagram.execute(_source(kind, f"{name}={example}")).errors == ()


def test_every_free_attribute_has_an_example_and_no_choice_attribute_has_one():
    missing = [
        f"{kind}.{a.name}"
        for kind, attrs in REFERENCE.attributes.items()
        for a in attrs
        if (a.example is None) != bool(a.choices)
    ]

    assert missing == []


def test_placement_examples_are_the_mangahub_values_and_compile(compile_diagram):
    placement = REFERENCE.placement
    direction = placement.directions[placement.directions.index("right-of")]

    assert placement.gap_example == "230"
    assert placement.axis_examples == ("right-of tui", "below tui")

    gap = f"{direction} tui {placement.gap}={placement.gap_example}"
    axes = " ".join(f"{axis}: {example}" for axis, example in zip(placement.axes, placement.axis_examples, strict=True))
    for tail in (gap, axes):
        assert compile_diagram.execute(_source("container", tail)).errors == ()

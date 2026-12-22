import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError, SourceSpan
from vellum.domain.model.entities import Component
from vellum.domain.model.values import Color, Description, ElementId, Name, Technology


def test_a_component_belongs_to_the_container_whose_block_it_is_in():
    parsed = AntlrModelSourceParser().parse(
        'system s "S" {\n'
        '  container backend "Backend" {\n'
        '    component library "library" tech="Gin" desc="Records progress." color=#aa0000\n'
        "  }\n"
        "}\n"
    )

    library = ElementId("library")
    assert parsed.model.components == (
        Component(
            library,
            Name("library"),
            ElementId("backend"),
            Technology("Gin"),
            Description("Records progress."),
            Color("#aa0000"),
        ),
    )
    assert parsed.spans[library] == SourceSpan(3, 14, 7)


@pytest.mark.parametrize(
    "source, position, message",
    [
        ('person a "A"\nsystem s "S" right-of a\n', (2, 14), "a system is placed in a view"),
        ('person a "A"\ncontainer c "C" {\n  component d "D" x: 0\n}\n', (3, 19), "a component is placed in a view"),
    ],
)
def test_placement_on_a_system_or_component_declaration_is_an_error(source, position, message):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)

    [error] = caught.value.errors
    assert ((error.line, error.col), error.message) == (position, message)


def test_a_mistake_inside_a_view_block_is_an_error_not_a_crash():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('system s "S"\nview context s {\n  5\n')

    assert caught.value.errors[0].line == 3

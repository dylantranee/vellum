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


def test_a_mistake_inside_a_view_block_is_an_error_not_a_crash():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('system s "S"\nview context s {\n  5\n')

    assert caught.value.errors[0].line == 3

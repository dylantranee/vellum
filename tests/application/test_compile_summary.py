"""The compile result summarises the parsed model: the counts the playground's
title block shows come from the application layer, not the browser."""

from pathlib import Path

from vellum.application.dto import DiagramSummary

SOURCE = (Path(__file__).parents[1] / "fixtures" / "mangahub-no-views.c4").read_text(
    encoding="utf-8"
)


def test_compile_result_summarises_people_systems_containers_and_relationships(
    compile_diagram,
):
    result = compile_diagram.execute(SOURCE)

    assert result.summary == DiagramSummary(
        people=2, systems=1, containers=7, relationships=8
    )


def test_a_source_with_an_error_has_no_summary(compile_diagram):
    result = compile_diagram.execute('person a "A"\na -> b "uses"\n')

    assert result.errors
    assert result.summary is None

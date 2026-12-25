"""A components drawing has the outline of the system once another container of it is there."""

import pytest

from tests.svgquery import parse_svg

SOURCE = (
    'person p "P"\nsystem hub "MangaHub" {{\n  container api "API" {{\n'
    '    component auth "Auth"\n    component lib "Lib" below auth\n  }}\n  container web "Web"\n}}\n'
    'system other "Other" {{\n  container far "Far"\n}}\nsystem x "X"\n{arrows}'
)


@pytest.fixture
def draw(compile_diagram):
    def draw(arrows="", more=""):
        result = compile_diagram.execute(SOURCE.format(arrows=arrows) + more)
        assert (result.errors, result.warnings) == ((), ())
        return result.drawing("components-api").svg

    return draw


def outlines(svg):
    return [b.id for b in parse_svg(svg).boundaries()]


@pytest.mark.parametrize(
    "arrows",
    ["", 'p -> auth "Uses"\n', 'lib -> x "Asks"\n', 'lib -> far "Asks"\n'],
    ids=["nothing", "a person", "a system", "a container of another system"],
)
def test_without_one_only_the_container_has_an_outline(draw, arrows):
    assert outlines(draw(arrows)) == ["api"]


def test_with_one_the_system_has_its_outline(draw):
    assert outlines(draw('web -> auth "Calls"\n')) == ["hub", "api"]


def test_a_hidden_one_does_not_count(draw):
    svg = draw('web -> auth "Calls"\n', more="view components api { hide web }\n")

    assert outlines(svg) == ["api"]


def test_a_containers_drawing_keeps_the_outline_of_its_system(compile_diagram):
    svg = compile_diagram.execute(SOURCE.format(arrows="")).drawing("containers-hub").svg

    assert outlines(svg) == ["hub"]

"""The container a components drawing looks inside stands where it is declared."""

import pytest

from tests.svgquery import parse_svg

SOURCE = (
    'system s "S" {{\n  container web "Web"\n  container api "API" {{\n'
    '    component auth "Auth"\n    component lib "Lib"{lib}\n  }}\n  container db "DB"\n}}\n'
    'web -> auth "Signs in"\nweb -> lib "Updates"\nlib -> db "Reads"\n'
)


@pytest.mark.parametrize("lib", ["", " below auth"])
def test_it_stands_between_the_containers_around_it(compile_diagram, lib):
    result = compile_diagram.execute(SOURCE.format(lib=lib))

    assert (result.errors, result.warnings) == ((), ())
    doc = parse_svg(result.drawing("components-api").svg)
    frame = doc.boundary("api")
    assert doc.node("web").right < frame.x
    assert frame.x + frame.w < doc.node("db").x


def test_its_components_keep_their_own_order(compile_diagram):
    doc = parse_svg(compile_diagram.execute(SOURCE.format(lib="")).drawing("components-api").svg)

    assert doc.node("auth").right < doc.node("lib").x


def test_it_comes_last_when_a_component_is_placed_against_a_later_container(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" {\n  container api "API" {\n    component auth "Auth" right-of web\n'
        '    component lib "Lib"\n  }\n  container web "Web"\n}\n'
        'web -> auth "Signs in"\nweb -> lib "Updates"\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.drawing("components-api").svg)
    assert doc.node("web").right < doc.boundary("api").x

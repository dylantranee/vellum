import pytest

from tests.svgquery import SVG_NS, parse_svg


def _colors(group) -> set[str]:
    """Every stroke and text fill used inside a node or boundary group,
    ignoring the white fills that every shape has."""
    colors = set()
    for el in group.el.iter():
        if el.get("stroke"):
            colors.add(el.get("stroke"))
        if el.tag == f"{{{SVG_NS}}}text" and el.get("fill"):
            colors.add(el.get("fill"))
    return colors


def test_theme_colors_every_element_of_its_kind(compile_diagram):
    result = compile_diagram.execute(
        "theme person color=#aa0000\n"
        'person a "A"\n'
        'person b "B" right-of a gap=100\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    assert _colors(doc.node("a")) == {"#aa0000"}
    assert _colors(doc.node("b")) == {"#aa0000"}


def test_inline_color_overrides_the_theme(compile_diagram):
    result = compile_diagram.execute(
        "theme container color=#aa0000\n"
        'container a "A"\n'
        'container b "B" color=#00aa00 right-of a gap=100\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    assert _colors(doc.node("a")) == {"#aa0000"}
    assert _colors(doc.node("b")) == {"#00aa00"}


def test_system_theme_colors_the_boundary(compile_diagram):
    result = compile_diagram.execute(
        "theme system color=#123456\n"
        'system s "S" { container a "A" }\n'
    )

    assert result.errors == ()
    assert _colors(parse_svg(result.svg).boundary("s")) == {"#123456"}


def test_unknown_theme_kind_is_an_error_at_the_kind(compile_diagram):
    result = compile_diagram.execute('person a "A"\ntheme database color=#123456\n')

    assert result.svg is None
    [error] = result.errors
    assert (error.line, error.col) == (2, 7)
    assert "database" in error.message


@pytest.mark.xfail(strict=True, reason="red")
def test_invalid_theme_color_is_an_error_at_the_colour(compile_diagram):
    result = compile_diagram.execute("theme person color=#12345\n")

    assert result.svg is None
    [error] = result.errors
    # 'theme person color=' is 19 characters: the colour starts at column 20.
    assert (error.line, error.col) == (1, 20)
    assert "#12345" in error.message

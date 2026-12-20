"""Sizing through the fake text layout: every character is 10px wide."""

from tests.svgquery import parse_svg

BACKEND = (
    'container backend "Backend" tech="Go, Gin"'
    ' desc="Serves the REST API and pushes progress, alerts, and chat."'
)


def test_description_wraps_greedily_at_200px(compile_diagram):
    result = compile_diagram.execute(BACKEND)

    backend = parse_svg(result.svg).node("backend")
    # 200px holds 20 characters; "Serves the REST API and" would be 23.
    assert backend.lines("desc") == [
        "Serves the REST API",
        "and pushes progress,",
        "alerts, and chat.",
    ]


def test_node_is_as_wide_as_its_widest_line_plus_padding(compile_diagram):
    result = compile_diagram.execute(BACKEND)

    backend = parse_svg(result.svg).node("backend")
    # Widest lines are 20 characters (200px), plus 16px padding on each side.
    assert backend.w == 232


def test_short_text_keeps_the_minimum_width(compile_diagram):
    result = compile_diagram.execute('container db "db"')

    # "[Container]" is 110px, + 32 padding = 142, below the 160px minimum.
    assert parse_svg(result.svg).node("db").w == 160


def test_more_description_lines_make_a_taller_node(compile_diagram):
    result = compile_diagram.execute(
        'container one "A" desc="short"\n'
        'container three "B" desc="one two three four five six seven eight nine ten eleven"\n'
    )

    doc = parse_svg(result.svg)
    one, three = doc.node("one"), doc.node("three")
    assert len(three.lines("desc")) == 3
    assert three.h > one.h

"""In the fake text layout every character is 10px wide."""

from tests.whole import containers, in_system

BACKEND = in_system(
    'container backend "Backend" tech="Go, Gin"'
    ' desc="Serves the REST API and pushes progress, alerts, and chat."'
)


def test_description_wraps_greedily_at_200px(compile_diagram):
    result = compile_diagram.execute(BACKEND)

    backend = containers(result).node("backend")
    # 200px holds 20 characters; "Serves the REST API and" would be 23.
    assert backend.lines("desc") == [
        "Serves the REST API",
        "and pushes progress,",
        "alerts, and chat.",
    ]


def test_node_is_wider_than_its_widest_line(compile_diagram):
    result = compile_diagram.execute(BACKEND)

    backend = containers(result).node("backend")
    # The widest lines are 20 characters (200px); padding comes on top.
    assert backend.w > 200


def test_nodes_with_short_text_share_a_minimum_width(compile_diagram):
    result = compile_diagram.execute(in_system('container db "db"\ncontainer x "x"'))

    doc = containers(result)
    # "[Container]" (110px) is the widest line of both; a floor keeps them equal.
    assert doc.node("db").w == doc.node("x").w > 110


def test_more_description_lines_make_a_taller_node(compile_diagram):
    result = compile_diagram.execute(
        in_system(
            'container one "A" desc="short"\n'
            'container three "B" desc="one two three four five six seven eight nine ten eleven twelve'
            ' thirteen fourteen fifteen sixteen seventeen eighteen"'
        )
    )

    doc = containers(result)
    one, three = doc.node("one"), doc.node("three")
    assert len(three.lines("desc")) > 3
    assert three.h > one.h

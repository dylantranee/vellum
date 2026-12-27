"""In the fake text layout every character is 10px wide."""

import pytest

from tests.svgquery import parse_svg, tspan_lines
from tests.whole import containers, in_system


def desc(compile_diagram, text, kind="container"):
    declaration = f'{kind} a "A" desc="{text}"'
    if kind == "container":
        return containers(compile_diagram.execute(in_system(declaration))).node("a")
    return parse_svg(compile_diagram.execute(declaration + "\n").svg).node("a")


def test_a_last_word_takes_one_from_the_line_above(compile_diagram):
    node = desc(compile_diagram, "Lets readers track and discuss it.")

    # Greedy wrapping at 200px gives "Lets readers track" / "and discuss it.".
    assert node.lines("desc") == ["Lets readers track", "and discuss it."]
    node = desc(compile_diagram, "Lets readers all track and discuss manga.")
    # Greedy: "Lets readers all" / "track and discuss" / "manga.".
    assert node.lines("desc") == ["Lets readers", "all track and", "discuss manga."]


def test_a_box_grows_when_no_break_keeps_every_word_in_company(compile_diagram):
    # Three words of 22 characters: at 200px one of them is always alone.
    node = desc(compile_diagram, "Publishes daily counts")

    assert node.lines("desc") == ["Publishes daily counts"]


def test_words_too_long_for_company_stay_alone(compile_diagram):
    node = desc(compile_diagram, "Internationalization internationalization")

    assert node.lines("desc") == ["Internationalization", "internationalization"]


def test_a_person_grows_until_no_word_is_alone(compile_diagram):
    # 148px inside the smallest person hold 14 characters, 170px hold 17.
    node = desc(compile_diagram, "Publishes new counts", "person")

    assert all(len(line.split()) > 1 for line in node.lines("desc"))


def test_people_in_one_drawing_grow_together(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" desc="Publishes new counts"\nperson b "B" desc="Reads"\n'
    )

    doc = parse_svg(result.svg)
    assert doc.node("a").w == doc.node("b").w > 180


@pytest.mark.parametrize("gap", [200, 220, 240])
def test_a_label_leaves_no_word_alone(compile_diagram, gap):
    result = compile_diagram.execute(
        in_system(
            f'container a "A"\ncontainer b "B" right-of a gap={gap}\n'
            'a -> b "Builds its seed catalog from"'
        )
    )

    lines = tspan_lines(containers(result).labels()["a->b"])
    assert all(len(line.split()) > 1 for line in lines)

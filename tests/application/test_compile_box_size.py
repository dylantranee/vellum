"""A box is at least 204 by 136 px, the proportions of c4model.com next to a person."""

import re

import pytest

from tests.svgquery import parse_svg

SOURCE = """person u "User" desc="Uses it."
system s "S" {{
  container c "C"{shape} {{
    component k "K"
  }}
}}
system o "Other"
u -> k "x"
k -> o "y"
"""


def nodes(compile_diagram, shape="", views="view containers s\nview components c\n"):
    result = compile_diagram.execute(SOURCE.format(shape=shape) + views)
    assert result.errors == ()
    return {node.id: node for d in result.drawings for node in parse_svg(d.svg).nodes()}


def test_systems_containers_and_components_have_the_same_smallest_size(compile_diagram):
    found = nodes(compile_diagram)

    assert {(found[id].w, found[id].h) for id in ("c", "o", "k")} == {(204, 136)}


@pytest.mark.parametrize("shape", ["", " shape=terminal", " shape=browser", " shape=database"])
def test_a_box_grows_past_it_for_its_text(compile_diagram, shape):
    text = " desc=\"" + "Keeps a long list of things. " * 8 + "\""
    grown = nodes(compile_diagram, shape + text, "view containers s\n")["c"]

    assert grown.w > 204 and grown.h > 136


def test_short_text_is_in_the_middle_of_the_box(compile_diagram):
    [svg] = [d.svg for d in compile_diagram.execute('system s "Shop"\n').drawings]
    box = parse_svg(svg).node("s")
    ys = [float(y) for y in re.findall(r'<tspan class="vellum-\w+" x="[\d.]+" y="([\d.]+)"', svg)]
    sizes = [float(s) for s in re.findall(r'<tspan [^>]*font-size="([\d.]+)"', svg)]

    above, below = ys[0] - sizes[0] - box.y, box.bottom - ys[-1]
    assert above == pytest.approx(below, abs=8)

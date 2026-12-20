"""Person proportions come from c4model.com, as written down in the c4-editorial
skill: for a person of width w, head radius 0.224w, body top 0.174w below the
head's centre, body height 0.6w (so the whole figure is about w tall), body
corner radius 0.174w, and two thin arm lines at 0.2w and 0.8w."""

import pytest

from tests.svgquery import SVG_NS, parse_svg

SOURCE = 'person reader "Reader" desc="Tracks manga and chats."'


def _children(node, tag):
    return [el for el in node.el if el.tag == f"{{{SVG_NS}}}{tag}"]


@pytest.mark.xfail(strict=True)
def test_person_uses_c4model_proportions(compile_diagram):
    reader = parse_svg(compile_diagram.execute(SOURCE).svg).node("reader")
    w, x, y = reader.w, reader.x, reader.y
    near = lambda v: pytest.approx(v, abs=0.05)  # noqa: E731

    assert reader.h == near(0.998 * w)  # head radius + offset + body = 0.224 + 0.174 + 0.6

    [head] = _children(reader, "circle")
    assert float(head.get("r")) == near(0.224 * w)
    assert float(head.get("cx")) == near(x + w / 2)
    assert float(head.get("cy")) == near(y + 0.224 * w)

    [body] = _children(reader, "rect")
    assert float(body.get("y")) == near(y + 0.398 * w)
    assert float(body.get("height")) == near(0.6 * w)
    assert float(body.get("rx")) == near(0.174 * w)

    arms = _children(reader, "line")
    assert sorted(float(a.get("x1")) for a in arms) == [near(x + 0.2 * w), near(x + 0.8 * w)]


@pytest.mark.xfail(strict=True)
def test_person_text_sits_below_the_head_inside_the_body(compile_diagram):
    reader = parse_svg(compile_diagram.execute(SOURCE).svg).node("reader")
    head_bottom = reader.y + 0.448 * reader.w

    [text] = _children(reader, "text")
    baselines = [float(t.get("y")) for t in text]
    name_size = float(text[0].get("font-size"))
    assert baselines[0] - name_size > head_bottom  # name's cap height clears the head
    assert baselines[-1] < reader.bottom

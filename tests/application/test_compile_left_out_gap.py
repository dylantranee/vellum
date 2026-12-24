"""A gap that is not written grows to fit the label of the arrow. It starts at 230 px beside a
box in a context view or a file with no view and no frame, and at 100 px elsewhere."""

import pytest

from tests.svgquery import parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

MODEL = 'person u "User"\nsystem s "Shop"\nu -> s "buys from"\n'


def draw(source):
    result = CompileDiagram(
        AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()
    ).execute(source)
    assert result.errors == ()
    return parse_svg(result.svg), result.warnings


def landscape(lines, model=MODEL):
    return f"{model}view landscape {{\n{lines}\n}}\n"


def label(doc, edge="u->s"):
    return tspan_lines(doc.labels()[edge])


@pytest.mark.parametrize("line", ["s right-of u", "u left-of s"])
def test_it_grows_until_no_word_of_the_label_is_alone(line):
    doc, warnings = draw(landscape(line))

    assert 100 < doc.node("s").x - doc.node("u").right < 130
    assert label(doc) == ["buys from"]
    assert warnings == ()


CONTEXT = MODEL + "view context s {{ {} }}\n"
NO_VIEW = 'person u "User" {}\nsystem s "Shop" {}\nu -> s "buys from"\n'


@pytest.mark.parametrize(
    "source",
    [
        CONTEXT.format("s right-of u"),
        CONTEXT.format("u left-of s"),
        NO_VIEW.format("", "right-of u"),
        NO_VIEW.format("left-of s", ""),
    ],
)
def test_it_is_230_beside_a_box_where_the_automatic_layout_uses_230(source):
    doc, warnings = draw(source)

    assert doc.node("s").x - doc.node("u").right == pytest.approx(230)
    assert warnings == ()


@pytest.mark.parametrize("source", [CONTEXT.format("s below u"), NO_VIEW.format("", "below u")])
def test_it_is_100_below_a_box_in_every_drawing(source):
    doc, _ = draw(source)

    assert doc.node("s").y - doc.node("u").bottom == pytest.approx(100)


def test_a_written_gap_in_a_context_view_is_drawn_as_written():
    doc, _ = draw(CONTEXT.format("s right-of u gap=150"))

    assert doc.node("s").x - doc.node("u").right == pytest.approx(150)


def test_it_stays_100_when_the_label_fits():
    doc, _ = draw(landscape("s right-of u", MODEL.replace("buys from", "uses")))

    assert doc.node("s").x - doc.node("u").right == pytest.approx(100)


def test_it_stays_100_without_an_arrow():
    doc, _ = draw(landscape("s right-of u", 'person u "User"\nsystem s "Shop"\n'))

    assert doc.node("s").x - doc.node("u").right == pytest.approx(100)


def test_a_written_gap_is_drawn_as_written():
    doc, warnings = draw(landscape("s right-of u gap=100"))

    assert doc.node("s").x - doc.node("u").right == pytest.approx(100)
    assert label(doc) == ["buys", "from"]
    assert warnings == ()


def test_it_grows_downwards_for_a_tall_label():
    text = "sends the order, the address and the payment details of every customer to the shop, then asks for a receipt"
    doc, _ = draw(landscape("s below u", MODEL.replace("buys from", text)))

    assert doc.node("s").y - doc.node("u").bottom > 100


def test_what_is_placed_against_the_moved_box_follows_it():
    model = MODEL + 'system p "A payment provider with a long name"\ns -> p "pays"\n'
    doc, _ = draw(landscape("s right-of u\np below s", model))
    s, p = doc.node("s"), doc.node("p")

    assert p.w > s.w
    assert p.x + p.w / 2 == pytest.approx(s.x + s.w / 2)


def test_it_grows_past_the_line_of_a_frame_without_a_warning():
    doc, warnings = draw(
        'person u "User"\nsystem s "Shop" { container web "Web App" right-of u }\nu -> web "buys from"\n'
    )

    assert doc.node("u").right < doc.boundary("s").x
    assert label(doc, "u->web") == ["buys from"]
    assert warnings == ()


def test_a_drawing_where_it_has_no_room_to_grow_still_compiles():
    # 2 px between s and p, less than s would move by.
    doc, _ = draw(
        MODEL + 'system p "Payments"\nview landscape {\n'
        "  s right-of u\n  p right-of u gap=262\n}\n"
    )

    assert doc.node("s").right <= doc.node("p").x

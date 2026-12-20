import pytest

from tests.svgquery import SVG_NS, parse_svg, tspan_lines

# b sits right of a with the same top, so the two overlap on the y axis.
STRAIGHT = (
    'person a "A"\n'
    'person b "B" right-of a gap=200\n'
    'a -> b "Uses" tech="HTTP"\n'
)


def test_straight_relationship_renders_dashed_edge_with_arrowhead_and_label(
    compile_diagram,
):
    result = compile_diagram.execute(STRAIGHT)

    assert result.errors == ()
    doc = parse_svg(result.svg)
    [edge] = doc.edges()
    assert (edge.source, edge.target, edge.bends) == ("a", "b", 0)
    a, b = doc.node("a"), doc.node("b")
    (x0, y0), (x1, y1) = edge.points
    assert (x0, x1) == (a.right, b.x)  # from a's right side to b's left side
    assert y0 == y1 and max(a.y, b.y) < y0 < min(a.bottom, b.bottom)
    assert edge.el.get("stroke-dasharray")
    assert edge.el.get("marker-end") == "url(#vd-arrow)"

    markers = [m for m in doc.root.iter(f"{{{SVG_NS}}}marker") if m.get("id") == "vd-arrow"]
    assert len(markers) == 1
    [chevron] = list(markers[0])
    assert chevron.get("fill") == "none"  # open chevron, not a filled triangle

    label = doc.labels()["a->b"]
    assert " ".join(tspan_lines(label, "label")) == "Uses [HTTP]"
    [background] = [el for el in label if el.tag == f"{{{SVG_NS}}}rect"]
    assert background.get("fill") == "#ffffff"


def test_relationship_label_text_is_dark_grey_444(compile_diagram):
    result = compile_diagram.execute(STRAIGHT)

    label = parse_svg(result.svg).labels()["a->b"]
    [text] = [el for el in label if el.tag == f"{{{SVG_NS}}}text"]
    assert text.get("fill") == "#444444"  # c4-editorial label colour


@pytest.mark.xfail(strict=True)
def test_relationship_line_and_arrowhead_are_dark_grey_444(compile_diagram):
    doc = parse_svg(compile_diagram.execute(STRAIGHT).svg)

    [edge] = doc.edges()
    assert edge.el.get("stroke") == "#444444"  # c4-editorial line colour
    [marker] = [m for m in doc.root.iter(f"{{{SVG_NS}}}marker") if m.get("id") == "vd-arrow"]
    [chevron] = list(marker)
    assert chevron.get("stroke") == "#444444"

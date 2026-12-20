from tests.svgquery import SVG_NS, parse_svg, tspan_lines

# Two persons with no description, sized by FixedWidthTextLayout (10 px/char):
# widest line "[Person]" = 80 px + 2*16 padding = 112 -> min width 160.
# Height = 44 (head) + 20*1.3 + 13*1.3 (name, meta) + 2*16 = 118.9.
# a sits at (0, 0), b at x = 160 + 200 = 360; the 40 px margin shifts both.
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
    # a spans x 40..200, b spans x 400..560; both share y 40..158.9, so the
    # straight segment runs through y = 40 + 118.9 / 2 = 99.45.
    assert edge.d == "M 200 99.45 L 400 99.45"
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

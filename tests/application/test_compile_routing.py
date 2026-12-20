"""Routing through the full pipeline. Persons without a description are
160 x 118.9 under FixedWidthTextLayout (see test_compile_relationships.py), and
the 40 px margin shifts the top-left-most node to (40, 40)."""

from tests.svgquery import parse_svg


def test_diagonal_relationship_routes_as_an_l_with_one_bend(compile_diagram):
    # a: (40, 40)..(200, 158.9). b: x = 200 + 200 = 400, y = 158.9 + 100 = 258.9.
    # No overlap on either axis: leave a's right side at its middle (y 99.45),
    # turn under b's center (x 480) and enter b's top.
    result = compile_diagram.execute(
        'person a "A"\n'
        'person b "B" x: right-of a gap=200 y: below a gap=100\n'
        'a -> b "Uses"\n'
    )

    assert result.errors == ()
    [edge] = parse_svg(result.svg).edges()
    assert edge.bends == 1
    assert edge.d == "M 200 99.45 L 480 99.45 L 480 258.9"


def test_from_and_to_hints_force_the_attachment_sides(compile_diagram):
    # Same placement as above, but leave a's bottom (x 120) and enter b's left
    # side at its middle (y 258.9 + 59.45 = 318.35).
    result = compile_diagram.execute(
        'person a "A"\n'
        'person b "B" x: right-of a gap=200 y: below a gap=100\n'
        'a -> b "Uses" from=bottom to=left\n'
    )

    assert result.errors == ()
    [edge] = parse_svg(result.svg).edges()
    assert edge.d == "M 120 158.9 L 120 318.35 L 400 318.35"


def _points(d: str) -> list[tuple[float, float]]:
    tokens = d.split()
    return [(float(tokens[i + 1]), float(tokens[i + 2])) for i in range(0, len(tokens), 3)]


def test_edges_sharing_a_side_spread_their_ports_ordered_by_the_other_end(
    compile_diagram,
):
    # t: (40, 40). k: x = 200 + 100 = 300, y = 158.9 + 100 = 258.9.
    # r: x = 460 + 100 = 560, top aligned with t (y 40).
    # Both edges use k's top (x 300..460): two ports at 300 + 160/3 and
    # 300 + 320/3, t's end (center x 120) first, then r's (center x 640).
    result = compile_diagram.execute(
        'person t "T"\n'
        'person k "K" x: right-of t gap=100 y: below t gap=100\n'
        'person r "R" x: right-of k gap=100 y: align-top t\n'
        't -> k "In" from=right to=top\n'
        'k -> r "Out" from=top to=left\n'
    )

    assert result.errors == ()
    into_k, out_of_k = parse_svg(result.svg).edges()
    assert _points(into_k.d) == [(200, 99.45), (353.33, 99.45), (353.33, 258.9)]
    assert _points(out_of_k.d) == [(406.67, 258.9), (406.67, 99.45), (560, 99.45)]

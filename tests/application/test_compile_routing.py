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

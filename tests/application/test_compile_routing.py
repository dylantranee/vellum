"""Routing through the full pipeline, asserted as relations between the
rendered nodes and paths. Exact coordinates are the router's tests' job
(tests/domain/layout/routing)."""

import re

import pytest

from tests.svgquery import label_rect, parse_svg

# b is right of and below a, with no overlap on either axis.
DIAGONAL = (
    'person a "A"\n'
    'person b "B" x: right-of a gap=200 y: below a gap=100\n'
)


def _on_right(point, box) -> bool:
    x, y = point
    return x == pytest.approx(box.right) and box.y <= y <= box.bottom


def _on_left(point, box) -> bool:
    x, y = point
    return x == pytest.approx(box.x) and box.y <= y <= box.bottom


def _on_top(point, box) -> bool:
    x, y = point
    return y == pytest.approx(box.y) and box.x <= x <= box.right


def _on_bottom(point, box) -> bool:
    x, y = point
    return y == pytest.approx(box.bottom) and box.x <= x <= box.right


def test_diagonal_relationship_routes_as_an_l_from_the_side_into_the_top(compile_diagram):
    result = compile_diagram.execute(DIAGONAL + 'a -> b "Uses"\n')

    assert result.errors == ()
    doc = parse_svg(result.svg)
    [edge] = doc.edges()
    assert edge.bends == 1
    assert _on_right(edge.points[0], doc.node("a"))
    assert _on_top(edge.points[-1], doc.node("b"))


def test_from_and_to_hints_force_the_attachment_sides(compile_diagram):
    result = compile_diagram.execute(DIAGONAL + 'a -> b "Uses" from=bottom to=left\n')

    assert result.errors == ()
    doc = parse_svg(result.svg)
    [edge] = doc.edges()
    assert edge.bends == 1
    assert _on_bottom(edge.points[0], doc.node("a"))
    assert _on_left(edge.points[-1], doc.node("b"))


def test_edges_sharing_a_side_get_distinct_ports_ordered_by_the_other_end(
    compile_diagram,
):
    # Both edges use k's top; t sits left of r, so t's port comes first.
    result = compile_diagram.execute(
        'person t "T"\n'
        'container k "K" x: right-of t gap=100 y: below t gap=100\n'
        'person r "R" x: right-of k gap=100 y: align-top t\n'
        't -> k "In" from=right to=top\n'
        'k -> r "Out" from=top to=left\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    into_k, out_of_k = doc.edges()
    k = doc.node("k")
    port_in, port_out = into_k.points[-1], out_of_k.points[0]
    assert _on_top(port_in, k) and _on_top(port_out, k)
    assert port_in[0] < port_out[0]


# c sits beside the edge's midpoint, where a centred label would land.
CROWDED = (
    'person a "A"\n'
    'person b "B" below a gap=200\n'
    'person c "C" x: left-of b gap=5 y: below a gap=60\n'
    'a -> b "Reads and writes x"\n'
)


def _intersects(rect, box) -> bool:
    x, y, w, h = rect
    return x < box.right and box.x < x + w and y < box.bottom and box.y < y + h


def test_label_moves_clear_of_a_node_in_the_way(compile_diagram):
    result = compile_diagram.execute(CROWDED)

    assert result.errors == ()
    assert result.warnings == ()
    doc = parse_svg(result.svg)
    rect = label_rect(doc.labels()["a->b"])
    for node in doc.nodes():
        assert not _intersects(rect, node), node.id


def test_canvas_contains_every_label(compile_diagram):
    result = compile_diagram.execute(CROWDED)

    doc = parse_svg(result.svg)
    x, y, w, h = label_rect(doc.labels()["a->b"])
    assert x + w <= float(doc.root.get("width"))
    assert y + h <= float(doc.root.get("height"))


def _runs_through(points, box) -> bool:
    return any(
        min(p[0], q[0]) < box.right
        and max(p[0], q[0]) > box.x
        and min(p[1], q[1]) < box.bottom
        and max(p[1], q[1]) > box.y
        for p, q in zip(points, points[1:])
    )


def test_forced_sides_facing_away_route_around_both_boxes(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\nperson b "B" right-of a\na -> b "x" from=left to=right\n'
    )

    assert result.warnings == ()
    doc = parse_svg(result.svg)
    [edge] = doc.edges()
    a, b = doc.node("a"), doc.node("b")
    assert _on_left(edge.points[0], a)
    assert _on_right(edge.points[-1], b)
    assert not _runs_through(edge.points, a)
    assert not _runs_through(edge.points, b)


def _numbers(d):
    return [tuple(map(float, part.split())) for part in re.findall(r"[-\d. ]+", d)]


def test_a_bend_is_a_curve_of_10px(compile_diagram):
    result = compile_diagram.execute(DIAGONAL + 'a -> b "Uses"\n')

    [edge] = parse_svg(result.svg).edges()
    (x, y) = edge.points[1]
    _, before, curve, _ = _numbers(edge.d)
    assert before == pytest.approx((x - 10, y))
    assert curve == pytest.approx((x, y, x, y + 10))


def test_a_bend_takes_at_most_half_of_a_short_part(compile_diagram):
    # The arrow steps down 16px, so each of its two curves gets 8px of that.
    result = compile_diagram.execute(
        'container a "A"\ncontainer b "B" x: right-of a gap=200 y: 16\n'
        'a -> b "Uses" from=right to=left\n'
    )

    [edge] = parse_svg(result.svg).edges()
    _, before, first, between, second, _ = _numbers(edge.d)
    (x, y0), (_, y1) = edge.points[1:3]
    assert y1 - y0 == pytest.approx(16)
    assert first == pytest.approx((x, y0, x, y0 + 8))
    assert before == pytest.approx((x - 8, y0))
    assert between == pytest.approx((x, y1 - 8))
    assert second == pytest.approx((x, y1, x + 8, y1))

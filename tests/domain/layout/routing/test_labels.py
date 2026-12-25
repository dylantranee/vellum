from __future__ import annotations

from collections.abc import Sequence

import pytest

from vellum.domain.layout.geometry import Rect, Side, Size
from vellum.domain.layout.problem import LayoutEdge, TextBlock, TextLine
from vellum.domain.layout.routing import OrthogonalRouter


class FixedLabelWrapper:
    """Like the real one, with every character 10 px wide and every line 20 px tall. Records
    the widths it was asked to wrap to."""

    CHAR = 10
    LINE = 20

    def __init__(self) -> None:
        self.calls: list[tuple[tuple[str, ...], float]] = []

    def __call__(self, paragraphs: Sequence[str], max_width: float) -> TextBlock:
        self.calls.append((tuple(paragraphs), max_width))
        texts: list[str] = []
        for paragraph in paragraphs:
            current = ""
            for word in paragraph.split():
                candidate = f"{current} {word}" if current else word
                if current and len(candidate) * self.CHAR > max_width:
                    texts.append(current)
                    current = word
                else:
                    current = candidate
            if current:
                texts.append(current)
        lines = tuple(
            TextLine(t, "label", 12, False, baseline=self.LINE * (n + 1) - 6)
            for n, t in enumerate(texts)
        )
        widest = max((len(t) * self.CHAR for t in texts), default=0)
        return TextBlock(lines, Size(widest, self.LINE * len(texts)))


LABEL = ("Uses", "[HTTP]")  # 40 and 60 px wide -> a 60 x 40 block


def test_label_is_centred_on_a_long_straight_segment_and_wrapped_to_180():
    # Route (100,40) -> (400,40): length 300, so wrap to min(180, 260) = 180.
    # Midpoint (250, 40); the 60 x 40 block centres on it.
    placed = {"a": Rect(0, 0, 100, 80), "b": Rect(400, 0, 100, 80)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    label = routes.routes[0].label
    assert wrapper.calls == [(LABEL, 180)]
    assert label.rect == Rect(220, 20, 60, 40)
    assert [line.text for line in label.text.lines] == ["Uses", "[HTTP]"]


def test_label_on_an_l_route_sits_on_its_longest_segment():
    # Route (100,25) -> (350,25) -> (350,200): legs of 250 and 175.
    # The 250 leg wins: wrap to min(180, 210) = 180, midpoint (225, 25).
    placed = {"a": Rect(0, 0, 100, 50), "b": Rect(300, 200, 100, 60)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    assert wrapper.calls == [(LABEL, 180)]
    assert routes.routes[0].label.rect == Rect(195, 5, 60, 40)


def test_label_on_an_l_route_whose_second_leg_is_longer_sits_on_that_leg():
    # Route (100,25) -> (150,25) -> (150,300): legs of 50 and 275.
    # Wrap to min(180, 235) = 180, midpoint (150, 162.5).
    placed = {"a": Rect(0, 0, 100, 50), "b": Rect(120, 300, 60, 60)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    assert wrapper.calls == [(LABEL, 180)]
    assert routes.routes[0].label.rect == Rect(120, 142.5, 60, 40)


# Route (100,40) -> (400,40), midpoint (250, 40). Candidates for the 60 x 40
# label, 8px clear of the anchor when offset:
#   centred (220, 20), left (182, 20), right (258, 20), above (220, -8), below (220, 48)
STRAIGHT = {"a": Rect(0, 0, 100, 80), "b": Rect(400, 0, 100, 80)}


def test_label_moves_left_when_a_node_covers_the_midpoint_slot():
    # The node spans x 248..340, y 0..30: it hits the centred slot (x 220..280)
    # but is 5px clear of the left one (x 182..242).
    placed = {**STRAIGHT, "n": Rect(248, 0, 92, 30)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL)]
    )

    assert routes.routes[0].label.rect == Rect(182, 20, 60, 40)


def test_label_moves_right_when_nodes_cover_the_centred_and_left_slots():
    # The node spans x 150..252, y 0..30: it hits the centred (x 220..280) and
    # left (x 182..242) slots but is 5px clear of the right one (x 258..318).
    placed = {**STRAIGHT, "n": Rect(150, 0, 102, 30)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL)]
    )

    assert routes.routes[0].label.rect == Rect(258, 20, 60, 40)


def test_label_moves_above_when_a_node_below_the_line_covers_the_side_slots():
    # The node spans x 150..350, y 50..150: it hits the centred, left and right
    # slots (all y 20..60) but clears the one above (y -8..32).
    placed = {**STRAIGHT, "n": Rect(150, 50, 200, 100)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL)]
    )

    assert routes.routes[0].label.rect == Rect(220, -8, 60, 40)


def test_label_moves_below_when_a_node_above_the_line_covers_the_other_slots():
    # The node spans x 150..350, y -100..30: it hits the centred, left, right
    # (y 20..60) and above (y -8..32) slots but clears the one below (y 48..88).
    placed = {**STRAIGHT, "n": Rect(150, -100, 200, 130)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL)]
    )

    assert routes.routes[0].label.rect == Rect(220, 48, 60, 40)


def test_edge_without_a_label_gets_none_and_wraps_nothing():
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(STRAIGHT, [LayoutEdge("a", "b")])

    assert routes.routes[0].label is None
    assert wrapper.calls == []


def test_label_stays_centred_with_a_warning_when_every_slot_hits_a_node():
    # The node spans x 150..350, y -100..150 and covers all five slots.
    placed = {**STRAIGHT, "n": Rect(150, -100, 200, 250)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL, Side.RIGHT, Side.LEFT)]
    )

    assert routes.routes[0].label.rect == Rect(220, 20, 60, 40)
    assert [(w.message, w.edge) for w in routes.warnings if w.message.startswith("label")] == [
        ("label of a -> b overlaps 'n'", 0)
    ]


def test_label_on_a_short_vertical_segment_still_wraps_to_180():
    # Route (50,80) -> (50,160): length 80. The label lies across a vertical
    # line, so the length bounds its height, not its width: wrap to 180.
    placed = {"a": Rect(0, 0, 100, 80), "b": Rect(0, 160, 100, 80)}
    wrapper = FixedLabelWrapper()

    OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    assert wrapper.calls == [(LABEL, 180)]


def test_label_on_a_short_segment_leaves_the_arrowhead_and_a_stub_visible():
    # Route (100,40) -> (200,40): length 100. The white background reaches 4 px
    # past the text on each side, and the 12 px arrowhead plus a 4 px stub must
    # stay visible at each end: wrap to 100 - 2 * (4 + 16) = 60.
    placed = {"a": Rect(0, 0, 100, 80), "b": Rect(200, 0, 100, 80)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    assert wrapper.calls == [(LABEL, 60)]
    label = routes.routes[0].label.rect
    assert label.right + 4 <= 200 - 16
    assert label.left - 4 >= 100 + 16


def test_label_too_wide_for_a_very_short_segment_wraps_to_180_and_sits_beside_it():
    # Route (100,40) -> (130,40): length 30 leaves no room on the line
    # (30 - 40 < 0), so wrap to 180 instead of one word per line.
    # Midpoint (115, 40): the centred, left and right slots (y 20..60) hit a
    # node (y 35..45); the slot above, (85, -8) to y 32, is clear.
    placed = {"a": Rect(0, 35, 100, 10), "b": Rect(130, 35, 100, 10)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(placed, [LayoutEdge("a", "b", LABEL)])

    assert set(wrapper.calls) == {(LABEL, 180)}
    assert routes.routes[0].label.rect == Rect(85, -8, 60, 40)


def test_a_label_moves_off_a_label_placed_before_it():
    # a -> b and b -> a share a's right and b's left side (y 0..48), so their
    # ports spread to 1/6 and 5/6: y 8 and 40. The first label centres on
    # (250, 8): x 220..280, y -12..28. The second one's centred (y 20..60), left
    # (x 182..242), right (x 258..318) and above (y -8..32) slots all hit it;
    # the slot below the line, y 48..88, is clear.
    placed = {"a": Rect(0, 0, 100, 48), "b": Rect(400, 0, 100, 48)}
    wrapper = FixedLabelWrapper()

    routes = OrthogonalRouter(wrapper).route(
        placed, [LayoutEdge("a", "b", LABEL), LayoutEdge("b", "a", LABEL)]
    )

    first, second = (r.label.rect for r in routes.routes)
    assert first == Rect(220, -12, 60, 40)
    assert second == Rect(220, 48, 60, 40)
    assert routes.warnings == ()


def test_a_label_sits_on_the_source_side_of_a_boundary_line_it_would_straddle():
    # a is outside a boundary whose left edge is x 260,
    # b is inside it. The segment (100,40) -> (400,40) has its midpoint at x 250,
    # so a centred 60 px label (x 220..280) would sit on the boundary line.
    # The part on a's side runs x 100..260 (160 px) and holds no arrowhead: wrap to
    # 160 - 2 * (4 + 6) = 140 and centre on x 180 -> x 150..210, clear of the line.
    wrapper = FixedLabelWrapper()
    boundary = Rect(260, -80, 320, 240)

    routes = OrthogonalRouter(wrapper).route(
        STRAIGHT, [LayoutEdge("a", "b", LABEL)], boundaries=[boundary]
    )

    assert wrapper.calls == [(LABEL, 140)]
    assert routes.routes[0].label.rect == Rect(150, 20, 60, 40)
    assert routes.warnings == ()


def test_a_label_that_only_meets_other_labels_warns_that_it_has_no_clear_spot():
    placed = {"a": Rect(0, 0, 100, 40), "b": Rect(200, 0, 100, 40)}
    edges = [LayoutEdge("a", "b", ("label",)) for _ in range(6)]

    routes = OrthogonalRouter(FixedLabelWrapper()).route(placed, edges)

    assert "no clear spot for the label of a -> b" in [w.message for w in routes.warnings]


def test_three_labels_on_long_arrows_between_the_same_boxes_all_find_a_spot():
    placed = {"a": Rect(0, 0, 100, 40), "b": Rect(1000, 0, 100, 40)}
    edges = [LayoutEdge("a", "b", ("label",)) for _ in range(3)]

    routes = OrthogonalRouter(FixedLabelWrapper()).route(placed, edges)

    assert routes.warnings == ()


def test_a_label_is_not_squeezed_into_a_short_part_before_a_boundary_line():
    # The arrow leaves b, inside the boundary, 80px from its left edge, x 420. That
    # part has room for 80 - 40 = 40px with the usual stub, so the label goes outside.
    wrapper = FixedLabelWrapper()
    placed = {"a": Rect(0, 0, 100, 80), "b": Rect(500, 0, 100, 80)}

    routes = OrthogonalRouter(wrapper).route(
        placed, [LayoutEdge("b", "a", ("Pushes progress",))], boundaries=[Rect(420, -80, 260, 240)]
    )

    assert routes.routes[0].label.rect.right < 420


def test_a_label_background_leaves_a_boundary_line_whole():
    # The 60px label centred on x 230 ends at x 260; its background, 4px wider,
    # would cover the line at x 262.
    placed = {"a": Rect(200, 0, 60, 50), "b": Rect(200, 300, 60, 50)}

    routes = OrthogonalRouter(FixedLabelWrapper()).route(
        placed, [LayoutEdge("a", "b", LABEL)], boundaries=[Rect(262, 0, 200, 400)]
    )

    assert routes.routes[0].label.rect.right + 4 <= 262


def test_a_label_with_every_slot_on_a_boundary_name_covers_it_with_a_warning():
    router = OrthogonalRouter(FixedLabelWrapper())

    routes = router.route(
        STRAIGHT, [LayoutEdge("a", "b", LABEL)], names={"s": Rect(110, -100, 280, 250)}
    )

    assert routes.routes[0].label.rect == Rect(220, 20, 60, 40)
    assert [w.message for w in routes.warnings] == ["label of a -> b covers the name of 's'"]

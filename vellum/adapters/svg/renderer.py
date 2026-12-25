"""The output honours docs/svg-contract.md."""

from __future__ import annotations

from collections.abc import Sequence
from xml.sax.saxutils import escape, quoteattr

from vellum.domain.layout.geometry import Point, Rect
from vellum.domain.layout.metrics import (
    BEND_RADIUS,
    BROWSER_TITLE_BAR,
    COMPONENT_BAR_HEIGHT,
    COMPONENT_BAR_STEP,
    COMPONENT_BAR_WIDTH,
    DATABASE_CAP_RY,
    JUMP_RADIUS,
    LABEL_PADDING,
    NODE_PADDING,
    PERSON_BODY_HEIGHT,
    PERSON_CORNER_RADIUS,
    PERSON_HEAD_RADIUS,
    body_top,
    person_body_top,
    person_text_area,
)
from vellum.domain.layout.scene import Jump, Route, Scene, SceneBoundary, SceneNode

FONT_STACK = "Inter, Helvetica, Arial, sans-serif"
EDGE_COLOR = "#444444"
LABEL_COLOR = "#444444"
_ARROWHEAD = 12

_DEFS = (
    "<defs>"
    '<marker id="vellum-arrow" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12"'
    ' markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">'
    f'<path d="M 1 1 L 11 6 L 1 11" fill="none" stroke="{EDGE_COLOR}" stroke-width="1.5"'
    ' stroke-linecap="round" stroke-linejoin="round"/>'
    "</marker>"
    "</defs>"
)


def _n(v: float) -> str:
    r = round(v, 2)
    return str(int(r)) if r == int(r) else str(r)


def _text(node: SceneNode) -> str:
    cx = node.rect.center.x
    if node.shape == "person":
        area_top, area_bottom = person_text_area(node.rect.w)
        slack = area_bottom - area_top - node.text.size.h
        top = node.rect.y + area_top + max(0.0, slack) / 2
    else:
        area_top = body_top(node.shape)
        top = node.rect.y + area_top + (node.rect.h - area_top - node.text.size.h) / 2
    spans = []
    for line in node.text.lines:
        weight = ' font-weight="bold"' if line.bold else ""
        spans.append(
            f'<tspan class="vellum-{line.role}" x="{_n(cx)}" y="{_n(top + line.baseline)}"'
            f' font-size="{_n(line.font_size)}"{weight}>{escape(line.text)}</tspan>'
        )
    return (
        f'<text text-anchor="middle" fill={quoteattr(node.color)}>' + "".join(spans) + "</text>"
    )


def _person(node: SceneNode) -> str:
    r = node.rect
    head_r = PERSON_HEAD_RADIUS * r.w
    body_y = r.y + person_body_top(r.w)
    body_h = PERSON_BODY_HEIGHT * r.w
    stroke = quoteattr(node.color)
    return (
        f'<rect x="{_n(r.x)}" y="{_n(body_y)}" width="{_n(r.w)}" height="{_n(body_h)}"'
        f' rx="{_n(PERSON_CORNER_RADIUS * r.w)}" fill="#ffffff" stroke={stroke} stroke-width="2"/>'
        f'<circle cx="{_n(r.center.x)}" cy="{_n(r.y + head_r)}" r="{_n(head_r)}"'
        f' fill="#ffffff" stroke={stroke} stroke-width="2"/>'
    )


def _box(node: SceneNode) -> str:
    r = node.rect
    return (
        f'<rect x="{_n(r.x)}" y="{_n(r.y)}" width="{_n(r.w)}" height="{_n(r.h)}"'
        f' rx="8" fill="#ffffff" stroke={quoteattr(node.color)} stroke-width="2"/>'
    )


def _terminal(node: SceneNode) -> str:
    r = node.rect
    return _box(node) + (
        f'<text x="{_n(r.x + 12)}" y="{_n(r.y + 24)}" font-size="16" font-weight="bold"'
        f' fill={quoteattr(node.color)}>&gt;_</text>'
    )


def _browser(node: SceneNode) -> str:
    r = node.rect
    c = quoteattr(node.color)
    bar = BROWSER_TITLE_BAR
    dots = "".join(
        f'<circle cx="{_n(r.x + 14 + 12 * i)}" cy="{_n(r.y + bar / 2)}" r="3.5" fill="#ffffff"/>'
        for i in range(3)
    )
    pill_x = r.x + 58
    return (
        _box(node)
        + f'<path d="M {_n(r.x)} {_n(r.y + bar)} L {_n(r.x)} {_n(r.y + 8)}'
        f' Q {_n(r.x)} {_n(r.y)} {_n(r.x + 8)} {_n(r.y)} L {_n(r.right - 8)} {_n(r.y)}'
        f' Q {_n(r.right)} {_n(r.y)} {_n(r.right)} {_n(r.y + 8)} L {_n(r.right)} {_n(r.y + bar)} Z"'
        f" fill={c} stroke={c} stroke-width=\"2\"/>"
        + dots
        + f'<rect x="{_n(pill_x)}" y="{_n(r.y + bar / 2 - 4)}" width="{_n(max(r.right - 12 - pill_x, 0))}"'
        f' height="8" rx="4" fill="#ffffff"/>'
    )


def _database(node: SceneNode) -> str:
    r = node.rect
    c = quoteattr(node.color)
    rx, ry = r.w / 2, DATABASE_CAP_RY
    return (
        f'<path d="M {_n(r.x)} {_n(r.y + ry)} L {_n(r.x)} {_n(r.bottom - ry)}'
        f' A {_n(rx)} {_n(ry)} 0 0 0 {_n(r.right)} {_n(r.bottom - ry)}'
        f' L {_n(r.right)} {_n(r.y + ry)}" fill="#ffffff" stroke={c} stroke-width="2"/>'
        f'<ellipse cx="{_n(r.center.x)}" cy="{_n(r.y + ry)}" rx="{_n(rx)}" ry="{_n(ry)}"'
        f' fill="#ffffff" stroke={c} stroke-width="2"/>'
    )


def _bar_tops(rect: Rect, left_ends: Sequence[float]) -> tuple[float, float]:
    """Below the arrowheads on the left edge, at ``left_ends``, that the bars would cover."""
    first = rect.y + 8
    room = _ARROWHEAD / 2 + 2
    y, tops = first, []
    for end in (*sorted(left_ends), float("inf")):
        while len(tops) < 2 and y + COMPONENT_BAR_HEIGHT + room <= end:
            tops.append(y)
            y += COMPONENT_BAR_STEP
        y = max(y, end + room)
    if tops[1] + COMPONENT_BAR_HEIGHT > rect.bottom - 8:
        return first, first + COMPONENT_BAR_STEP
    return tops[0], tops[1]


def _component(node: SceneNode, left_ends: Sequence[float]) -> str:
    r = node.rect
    return _box(node) + "".join(
        f'<rect x="{_n(r.x - COMPONENT_BAR_WIDTH / 2)}" y="{_n(top)}"'
        f' width="{_n(COMPONENT_BAR_WIDTH)}" height="{_n(COMPONENT_BAR_HEIGHT)}" rx="2"'
        f' fill="#ffffff" stroke={quoteattr(node.color)} stroke-width="2"/>'
        for top in _bar_tops(r, left_ends)
    )


_SHAPES = {
    "person": _person,
    "box": _box,
    "terminal": _terminal,
    "browser": _browser,
    "database": _database,
}


def _node(node: SceneNode, left_ends: Sequence[float]) -> str:
    r = node.rect
    if node.shape == "component":
        shape = _component(node, left_ends)
    else:
        shape = _SHAPES[node.shape](node)
    return (
        f'<g class="vellum-node" data-id={quoteattr(node.id)} data-kind={quoteattr(node.kind)}'
        f' data-shape={quoteattr(node.shape)} data-x="{_n(r.x)}" data-y="{_n(r.y)}"'
        f' data-w="{_n(r.w)}" data-h="{_n(r.h)}">' + shape + _text(node) + "</g>"
    )


def _left_ends(scene: Scene) -> dict[str, list[float]]:
    left = {n.id: n.rect.left for n in scene.nodes}
    ends: dict[str, list[float]] = {id: [] for id in left}
    for route in scene.edges:
        for id, p in ((route.source, route.points[0]), (route.target, route.points[-1])):
            if p.x == left[id]:
                ends[id].append(p.y)
    return ends


def _boundary(boundary: SceneBoundary) -> str:
    r = boundary.rect
    c = quoteattr(boundary.color)
    id, line = boundary.id, f' rx="12" fill="none" stroke={c} stroke-width="2"'
    if boundary.kind == "group":
        id = id[1:-1]
        line = (
            f' rx="12" fill="none" stroke={c} stroke-width="2.5"'
            ' stroke-dasharray="0.1 6" stroke-linecap="round"'
        )
    name = boundary.name_rect
    spans = "".join(
        f'<tspan class="vellum-{line.role}" x="{_n(name.x)}" y="{_n(name.y + line.baseline)}"'
        f' font-size="{_n(line.font_size)}"'
        + (' font-weight="bold"' if line.bold else "")
        + f">{escape(line.text)}</tspan>"
        for line in boundary.text.lines
    )
    return (
        f'<g class="vellum-boundary" data-id={quoteattr(id)} data-kind={quoteattr(boundary.kind)}'
        f' data-x="{_n(r.x)}" data-y="{_n(r.y)}" data-w="{_n(r.w)}" data-h="{_n(r.h)}">'
        f'<rect x="{_n(r.x)}" y="{_n(r.y)}" width="{_n(r.w)}" height="{_n(r.h)}"{line}/>'
        f'<text text-anchor="start" fill={c}>{spans}</text></g>'
    )


def _length(p: Point, q: Point) -> float:
    return abs(q.x - p.x) + abs(q.y - p.y)


def _towards(corner: Point, other: Point, distance: float) -> Point:
    length = _length(corner, other)
    part = distance / length if length else 0.0
    return Point(
        corner.x + (other.x - corner.x) * part, corner.y + (other.y - corner.y) * part
    )


def _path_data(route: Route) -> str:
    points = route.points
    parts = [f"M {_n(points[0].x)} {_n(points[0].y)}"]
    for n, (before, corner) in enumerate(zip(points, points[1:]), start=2):
        parts += _breaks(route.jumps, before, corner)
        if n == len(points):
            break
        after = points[n]
        radius = min(
            BEND_RADIUS,
            _length(before, corner) / 2,
            _length(corner, after) / 2,
            *(
                abs(x - corner.x)
                for part in ((before, corner), (corner, after))
                for jump in _jumps_on(route.jumps, *part)
                for x in (jump.left, jump.right)
            ),
        )
        start, end = _towards(corner, before, radius), _towards(corner, after, radius)
        parts.append(f"L {_n(start.x)} {_n(start.y)}")
        parts.append(f"Q {_n(corner.x)} {_n(corner.y)} {_n(end.x)} {_n(end.y)}")
    return " ".join([*parts, f"L {_n(points[-1].x)} {_n(points[-1].y)}"])


def _jumps_on(jumps: Sequence[Jump], p: Point, q: Point) -> list[Jump]:
    lo, hi = min(p.x, q.x), max(p.x, q.x)
    return [j for j in jumps if p.y == q.y == j.y and lo <= j.left and j.right <= hi]


def _breaks(jumps: Sequence[Jump], p: Point, q: Point) -> list[str]:
    """Where the line stops for its jumps, which are not dashed."""
    return [
        f"L {_n(near)} {_n(p.y)} M {_n(far)} {_n(p.y)}"
        for jump in _jumps_on(jumps, p, q)
        for near, far in [(jump.left, jump.right) if p.x < q.x else (jump.right, jump.left)]
    ]


def _edge(key: str, route: Route) -> str:
    line = f' fill="none" stroke="{EDGE_COLOR}" stroke-width="1.5"'
    return (
        f'<path class="vellum-edge" data-from={quoteattr(route.source)}'
        f' data-to={quoteattr(route.target)} data-bends="{route.bends}" d="{_path_data(route)}"'
        f'{line} stroke-dasharray="6 4" marker-end="url(#vellum-arrow)"/>'
    ) + "".join(
        f'<path class="vellum-jump" data-edge={quoteattr(key)} d="{_jump_data(jump)}"{line}/>'
        for jump in route.jumps
    )


def _jump_data(jump: Jump) -> str:
    r = JUMP_RADIUS
    top, arc = _n(jump.y - r), f"A {_n(r)} {_n(r)} 0 0 1"
    return (
        f"M {_n(jump.left)} {_n(jump.y)} {arc} {_n(jump.left + r)} {top}"
        f" L {_n(jump.right - r)} {top} {arc} {_n(jump.right)} {_n(jump.y)}"
    )


def _label(key: str, route: Route) -> str:
    if route.label is None:
        return ""
    r = route.label.rect
    p = LABEL_PADDING
    spans = "".join(
        f'<tspan class="vellum-label" x="{_n(r.center.x)}" y="{_n(r.y + line.baseline)}"'
        f' font-size="{_n(line.font_size)}">{escape(line.text)}</tspan>'
        for line in route.label.text.lines
    )
    return (
        f'<g class="vellum-label" data-edge={quoteattr(key)}>'
        f'<rect x="{_n(r.x - p)}" y="{_n(r.y - p)}" width="{_n(r.w + 2 * p)}"'
        f' height="{_n(r.h + 2 * p)}" fill="#ffffff"/>'
        f'<text text-anchor="middle" fill="{LABEL_COLOR}">{spans}</text></g>'
    )


def _edge_keys(routes: tuple[Route, ...]) -> list[str]:
    seen: dict[str, int] = {}
    keys = []
    for route in routes:
        base = f"{route.source}->{route.target}"
        seen[base] = seen.get(base, 0) + 1
        keys.append(base if seen[base] == 1 else f"{base}#{seen[base]}")
    return keys


class SvgSceneRenderer:
    def render(self, scene: Scene) -> str:
        w, h = _n(scene.width), _n(scene.height)
        body = "".join(_boundary(b) for b in scene.boundaries)
        keys = _edge_keys(scene.edges)
        body += "".join(_edge(key, e) for key, e in zip(keys, scene.edges))
        left_ends = _left_ends(scene)
        body += "".join(_node(n, left_ends[n.id]) for n in scene.nodes)
        body += "".join(_label(key, e) for key, e in zip(keys, scene.edges))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" class="vellum-diagram" width="{w}"'
            f' height="{h}" viewBox="0 0 {w} {h}" font-family={quoteattr(FONT_STACK)}>'
            + _DEFS
            + '<rect width="100%" height="100%" fill="#ffffff"/>'
            + body
            + "</svg>"
        )

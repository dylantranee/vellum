"""``SceneRenderer`` adapter: hand-written SVG honouring docs/svg-contract.md."""

from __future__ import annotations

from xml.sax.saxutils import escape, quoteattr

from vd.domain.layout.metrics import NODE_PADDING, PERSON_HEAD_DIAMETER, body_top
from vd.domain.layout.scene import Scene, SceneNode

FONT_STACK = "Inter, Helvetica, Arial, sans-serif"


def _n(v: float) -> str:
    r = round(v, 2)
    return str(int(r)) if r == int(r) else str(r)


def _text(node: SceneNode) -> str:
    cx = node.rect.center.x
    top = node.rect.y + body_top(node.shape) + NODE_PADDING
    spans = []
    for line in node.text.lines:
        weight = ' font-weight="bold"' if line.bold else ""
        spans.append(
            f'<tspan class="vd-{line.role}" x="{_n(cx)}" y="{_n(top + line.baseline)}"'
            f' font-size="{_n(line.font_size)}"{weight}>{escape(line.text)}</tspan>'
        )
    return (
        f'<text text-anchor="middle" fill={quoteattr(node.color)}>' + "".join(spans) + "</text>"
    )


def _person(node: SceneNode) -> str:
    r = node.rect
    head_r = PERSON_HEAD_DIAMETER / 2
    body_y = r.y + body_top("person")
    return (
        f'<rect x="{_n(r.x)}" y="{_n(body_y)}" width="{_n(r.w)}" height="{_n(r.bottom - body_y)}"'
        f' rx="28" fill="#ffffff" stroke={quoteattr(node.color)} stroke-width="2"/>'
        f'<circle cx="{_n(r.center.x)}" cy="{_n(r.y + head_r)}" r="{_n(head_r)}"'
        f' fill="#ffffff" stroke={quoteattr(node.color)} stroke-width="2"/>'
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


_SHAPES = {"person": _person, "box": _box, "terminal": _terminal}


def _node(node: SceneNode) -> str:
    r = node.rect
    shape = _SHAPES[node.shape](node)
    return (
        f'<g class="vd-node" data-id={quoteattr(node.id)} data-kind={quoteattr(node.kind)}'
        f' data-shape={quoteattr(node.shape)} data-x="{_n(r.x)}" data-y="{_n(r.y)}"'
        f' data-w="{_n(r.w)}" data-h="{_n(r.h)}">' + shape + _text(node) + "</g>"
    )


class SvgSceneRenderer:
    def render(self, scene: Scene) -> str:
        w, h = _n(scene.width), _n(scene.height)
        body = "".join(_node(n) for n in scene.nodes)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" class="vd-diagram" width="{w}"'
            f' height="{h}" viewBox="0 0 {w} {h}" font-family={quoteattr(FONT_STACK)}>'
            '<rect width="100%" height="100%" fill="#ffffff"/>'
            + body
            + "</svg>"
        )

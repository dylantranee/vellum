"""Read the frozen SVG contract (docs/svg-contract.md) out of rendered SVG."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass

SVG_NS = "http://www.w3.org/2000/svg"
_NS = {"s": SVG_NS}


def _classes(el: ET.Element) -> list[str]:
    return el.get("class", "").split()


def _num(el: ET.Element, attr: str) -> float:
    return float(el.attrib[attr])


@dataclass
class Box:
    el: ET.Element

    @property
    def id(self) -> str:
        return self.el.attrib["data-id"]

    @property
    def kind(self) -> str:
        return self.el.attrib["data-kind"]

    @property
    def shape(self) -> str:
        return self.el.attrib["data-shape"]

    @property
    def x(self) -> float:
        return _num(self.el, "data-x")

    @property
    def y(self) -> float:
        return _num(self.el, "data-y")

    @property
    def w(self) -> float:
        return _num(self.el, "data-w")

    @property
    def h(self) -> float:
        return _num(self.el, "data-h")

    @property
    def right(self) -> float:
        return self.x + self.w

    @property
    def bottom(self) -> float:
        return self.y + self.h

    def lines(self, role: str | None = None) -> list[str]:
        return tspan_lines(self.el, role)


@dataclass
class Edge:
    el: ET.Element

    @property
    def source(self) -> str:
        return self.el.attrib["data-from"]

    @property
    def target(self) -> str:
        return self.el.attrib["data-to"]

    @property
    def bends(self) -> int:
        return int(self.el.attrib["data-bends"])

    @property
    def d(self) -> str:
        return self.el.attrib["d"]

    @property
    def points(self) -> list[tuple[float, float]]:
        """Between the two ends, the corner of each rounded bend."""
        unbroken = re.sub(r" L [-\d.]+ [-\d.]+ M [-\d.]+ [-\d.]+", "", self.d)
        commands = re.findall(r"([MLQ])([-\d. ]+)", unbroken)
        assert "".join(c for c, _ in commands) == "M" + "LQ" * self.bends + "L"
        numbers = [tuple(map(float, n.split())) for _, n in commands]
        return [numbers[0], *(n[:2] for n in numbers[2:-1:2]), numbers[-1]]


def tspan_lines(el: ET.Element, role: str | None = None) -> list[str]:
    out = []
    for t in el.iter(f"{{{SVG_NS}}}tspan"):
        if role is None or f"vellum-{role}" in _classes(t):
            out.append("".join(t.itertext()))
    return out


@dataclass
class SvgDoc:
    root: ET.Element

    def _groups(self, cls: str) -> list[ET.Element]:
        return [el for el in self.root.iter() if cls in _classes(el)]

    def nodes(self) -> list[Box]:
        return [Box(el) for el in self._groups("vellum-node")]

    def node(self, id: str) -> Box:
        matches = [n for n in self.nodes() if n.id == id]
        assert len(matches) == 1, f"expected one vellum-node '{id}', found {len(matches)}"
        return matches[0]

    def boundaries(self) -> list[Box]:
        return [Box(el) for el in self._groups("vellum-boundary")]

    def boundary(self, id: str) -> Box:
        matches = [b for b in self.boundaries() if b.id == id]
        assert len(matches) == 1, f"expected one vellum-boundary '{id}', found {len(matches)}"
        return matches[0]

    def jumps(self) -> list[tuple[str, tuple[float, float, float]]]:
        """The key of the arrow, then the left end, the right end and the line's height."""
        found = []
        for el in self._groups("vellum-jump"):
            numbers = [float(n) for n in re.findall(r"-?[\d.]+", el.attrib["d"])]
            found.append((el.attrib["data-edge"], (numbers[0], numbers[-2], numbers[1])))
        return found

    def edges(self) -> list[Edge]:
        return [Edge(el) for el in self._groups("vellum-edge")]

    def labels(self) -> dict[str, ET.Element]:
        # The contract uses class vellum-label on the <g> and on its tspans.
        return {
            el.attrib["data-edge"]: el
            for el in self._groups("vellum-label")
            if el.tag == f"{{{SVG_NS}}}g"
        }


def label_rect(label: ET.Element) -> tuple[float, float, float, float]:
    [rect] = [el for el in label if el.tag == f"{{{SVG_NS}}}rect"]
    return tuple(float(rect.get(k)) for k in ("x", "y", "width", "height"))


def parse_svg(svg: str) -> SvgDoc:
    root = ET.fromstring(svg)
    assert root.tag == f"{{{SVG_NS}}}svg", f"root is {root.tag}, not svg"
    return SvgDoc(root)


def drawn(result, source: str):
    """The drawing of the last view that ``source`` writes, or without one the closest."""
    written = re.findall(r"^view (\w+)(?: (\w+))?", source, re.M)
    if not written:
        return parse_svg(result.drawings[-1].svg)
    return parse_svg(result.drawing("-".join(filter(None, written[-1]))).svg)

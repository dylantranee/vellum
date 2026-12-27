"""A label's background covers no other arrow where another spot is clear."""

import pytest

from tests.svgquery import label_rect, parse_svg
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

SHOP = """system shop "Shop" {
  container backend "Backend" desc="Serves the REST API and pushes progress, alerts, and chat." shape=terminal
  container redis "Redis"
  container catalog "Catalog service"
  container db "Database"
  redis right-of backend
  catalog below redis
  db below backend
}
backend -> redis "Caches manga details in"
backend -> catalog "Queries and updates manga" tech="gRPC :9092, 2 s deadline"
backend -> db "Reads and writes"
"""


def draw(source, key=None):
    result = CompileDiagram(
        AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer()
    ).execute(source)
    assert result.errors == ()
    drawing = result.drawings[-1] if key is None else result.drawing(key)
    return parse_svg(drawing.svg), [w.message for w in result.warnings]


def covered(doc):
    found = []
    for key, label in doc.labels().items():
        x, y, w, h = label_rect(label)
        for edge in doc.edges():
            name = f"{edge.source}->{edge.target}"
            for (x1, y1), (x2, y2) in zip(edge.points, edge.points[1:]):
                across = min(x1, x2) < x + w and max(x1, x2) > x
                if name != key and across and min(y1, y2) < y + h and max(y1, y2) > y:
                    found.append((key, name))
    return found


def test_a_label_slides_along_its_line_rather_than_cover_an_arrow():
    doc, warnings = draw(SHOP)

    assert covered(doc) == []
    assert warnings == []
    x, _, w, _ = label_rect(doc.labels()["backend->catalog"])
    [edge] = [e for e in doc.edges() if e.target == "catalog"]
    assert any(x < px < x + w for px, _ in edge.points)


@pytest.mark.parametrize("gap", [150, 200, 260, 320])
def test_it_holds_for_other_gaps(gap):
    doc, _ = draw(SHOP.replace("catalog below redis", f"catalog below redis gap={gap}"))

    assert covered(doc) == []


def test_a_label_with_no_spot_off_the_other_arrows_says_which_it_covers():
    curtain = "".join(f't -> b "a{n}"\n' for n in range(8))
    _, warnings = draw(
        'group "G" {\n  system t "T"\n  system b "B"\n  system l "L"\n  system r "R"\n'
        "  l left-of t gap=56 below t gap=264\n  r right-of t gap=56 below t gap=264\n  b below t gap=664\n}\n"
        f'{curtain}l -> r "Sends the orders"\n',
        "landscape",
    )

    assert "label of l -> r covers the arrow t -> b in view landscape" in warnings


def test_a_drawing_with_very_many_arrows_does_not_look():
    boxes = "".join(f'system s{n} "S"{" right-of s0" if n == 1 else ""}\n' for n in range(22))
    arrows = "".join(f's{n} -> s{m} "x"\n' for n in range(22) for m in range(n))
    _, warnings = draw(boxes + arrows)

    assert not [w for w in warnings if "covers the arrow" in w]

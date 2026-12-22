"""MangaHub acceptance: the containers view of examples/mangahub.c4 against the facts read off
docs/reference/mangahub.png (the plan's "MangaHub acceptance assertions")."""

from pathlib import Path

import pytest

from tests.fakes import FixedWidthTextLayout
from tests.svgquery import label_rect, parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

SOURCE = (Path(__file__).parents[2] / "examples" / "mangahub.c4").read_text(encoding="utf-8")

LABELS = {
    "reader->tui": "Uses the terminal UI",
    "admin->release": "Runs releases with",
    "tui->backend": "Calls the API and receives progress, alerts, and chat"
    " [HTTP :8080, TCP :9090, UDP :9091, WS]",
    "release->backend": "Publishes a chapter release via [HTTP, admin JWT]",
    "backend->redis": "Caches manga details in [Redis protocol]",
    "backend->catalog": "Queries and updates manga [gRPC :9092, 2 s deadline]",
    "backend->backend_db": "Reads and writes [SQL]",
    "catalog->catalog_db": "Reads and writes [SQL]",
}


@pytest.fixture(
    params=[EstimatedTextLayout(), FixedWidthTextLayout(10.0)],
    ids=["estimated-text", "fixed-width-text"],
)
def doc(request):
    compile_diagram = CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=request.param,
        renderer=SvgSceneRenderer(),
    )
    result = compile_diagram.execute(SOURCE)
    assert result.errors == ()
    return parse_svg(result.drawing("containers-mangahub").svg)


def _left_of(a, b) -> bool:
    return a.right <= b.x


def _above(a, b) -> bool:
    return a.bottom <= b.y


def test_people_sit_left_of_the_boundary_reader_above_admin(doc):
    persons = [n for n in doc.nodes() if n.kind == "person"]
    assert sorted(p.id for p in persons) == ["admin", "reader"]
    boundary = doc.boundary("mangahub")
    for person in persons:
        assert person.right < boundary.x
    assert _above(doc.node("reader"), doc.node("admin"))


def test_one_boundary_labelled_mangahub_software_system(doc):
    [boundary] = doc.boundaries()
    assert boundary.lines("name") == ["MangaHub"]
    assert boundary.lines("meta") == ["[Software System]"]


def test_seven_containers_inside_the_boundary_with_their_shapes(doc):
    containers = [n for n in doc.nodes() if n.kind == "container"]
    assert len(containers) == 7
    boundary = doc.boundary("mangahub")
    for c in containers:
        assert boundary.x < c.x and c.right < boundary.right
        assert boundary.y < c.y and c.bottom < boundary.bottom
        [meta] = c.lines("meta")
        assert meta.startswith("[Container: ") and meta.endswith("]")
    shapes = {c.id: c.shape for c in containers}
    assert shapes == {
        "tui": "browser",
        "release": "terminal",
        "backend": "terminal",
        "catalog": "terminal",
        "redis": "database",
        "backend_db": "database",
        "catalog_db": "database",
    }


def test_relative_positions_match_the_reference(doc):
    n = doc.node
    assert _left_of(n("tui"), n("backend"))
    assert _above(n("tui"), n("release"))
    assert _above(n("backend"), n("backend_db"))
    assert _above(n("catalog"), n("catalog_db"))
    assert _left_of(n("backend"), n("redis"))
    assert _left_of(n("backend"), n("catalog"))
    assert _above(n("redis"), n("catalog"))


def _points(d: str) -> list[tuple[float, float]]:
    tokens = d.split()
    assert all(t in ("M", "L") for t in tokens[::3])
    return [(float(tokens[i + 1]), float(tokens[i + 2])) for i in range(0, len(tokens), 3)]


def test_eight_dashed_relationships_with_arrowheads_and_expected_bends(doc):
    edges = {f"{e.source}->{e.target}": e for e in doc.edges()}
    assert len(doc.edges()) == 8
    assert set(edges) == set(LABELS)
    for edge in edges.values():
        assert edge.el.get("stroke-dasharray")
        assert edge.el.get("marker-end") == "url(#vellum-arrow)"
    one_bend = {"tui->backend", "release->backend", "backend->redis"}
    for key, edge in edges.items():
        assert edge.bends == (1 if key in one_bend else 0), key
        assert edge.bends == len(_points(edge.d)) - 2


def test_tui_and_redis_edges_attach_to_backend_top_at_distinct_points(doc):
    edges = {f"{e.source}->{e.target}": e for e in doc.edges()}
    backend = doc.node("backend")
    into = _points(edges["tui->backend"].d)[-1]
    out = _points(edges["backend->redis"].d)[0]
    for x, y in (into, out):
        assert y == pytest.approx(backend.y)
        assert backend.x < x < backend.right
    assert into != out


def test_each_label_reads_description_then_tech(doc):
    labels = doc.labels()
    assert set(labels) == set(LABELS)
    for key, text in LABELS.items():
        assert " ".join(tspan_lines(labels[key], "label")) == text, key


def test_backend_to_backend_db_points_straight_at_the_db_centre(doc):
    edges = {f"{e.source}->{e.target}": e for e in doc.edges()}
    db = doc.node("backend_db")
    edge = edges["backend->backend_db"]
    (x0, _), (x1, y1) = _points(edge.d)[0], _points(edge.d)[-1]
    assert edge.bends == 0
    assert x0 == x1 == pytest.approx(db.x + db.w / 2, abs=0.01)
    assert y1 == pytest.approx(db.y)


def test_arrows_on_backend_bottom_sit_symmetric_about_its_centre():
    # release -> Backend comes in and Backend -> backend.db goes out on Backend's
    # bottom, the same distance either side of its centre (user request). The
    # example's backend.db gap is tuned to real text widths, so this runs with
    # the real EstimatedTextLayout only, not the fixed-width fake.
    result = CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=EstimatedTextLayout(),
        renderer=SvgSceneRenderer(),
    ).execute(SOURCE)
    doc = parse_svg(result.drawing("containers-mangahub").svg)
    edges = {f"{e.source}->{e.target}": e for e in doc.edges()}
    backend = doc.node("backend")
    centre = backend.x + backend.w / 2
    into = _points(edges["release->backend"].d)[-1]
    out = _points(edges["backend->backend_db"].d)[0]
    assert into[1] == out[1] == pytest.approx(backend.bottom)
    assert centre - into[0] == pytest.approx(out[0] - centre, abs=2)


def test_labels_of_arrows_from_persons_sit_outside_the_boundary(doc):
    boundary = doc.boundary("mangahub")
    labels = doc.labels()
    for person, key in (("reader", "reader->tui"), ("admin", "admin->release")):
        x, _, w, _ = label_rect(labels[key])
        assert doc.node(person).right < x and x + w < boundary.x, key

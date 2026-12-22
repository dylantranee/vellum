"""MangaHub acceptance: the context and components views of examples/mangahub.c4
against docs/reference/mangahub-context.png and mangahub-backend-components.png,
and the TUI client's components against the diagram of them in MangaHub's own
architecture page. Every expected fact is read off those, not off Vellum."""

from pathlib import Path

import pytest

from tests.fakes import FixedWidthTextLayout
from tests.svgquery import label_rect, parse_svg, tspan_lines
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

EXAMPLE = Path(__file__).parents[2] / "examples" / "mangahub.c4"
TUI_CLIENT = Path(__file__).parents[1] / "fixtures" / "tui-client.c4"


def _compile(path: Path, text_layout):
    result = CompileDiagram(
        parser=AntlrModelSourceParser(), text_layout=text_layout, renderer=SvgSceneRenderer()
    ).execute(path.read_text(encoding="utf-8"))
    assert result.errors == ()
    return result


@pytest.fixture(
    params=[EstimatedTextLayout(), FixedWidthTextLayout(10.0)],
    ids=["estimated-text", "fixed-width-text"],
    scope="module",
)
def drawing(request):
    return lambda path, key: parse_svg(_compile(path, request.param).drawing(key).svg)


@pytest.fixture
def context(drawing):
    return drawing(EXAMPLE, "context-mangahub")


@pytest.fixture
def backend(drawing):
    return drawing(EXAMPLE, "components-backend")


@pytest.fixture
def tui_client(drawing):
    return drawing(TUI_CLIENT, "components-tui")


def _labels(doc) -> dict[str, str]:
    return {key: " ".join(tspan_lines(el, "label")) for key, el in doc.labels().items()}


def _type_lines(doc) -> dict[str, str]:
    return {" ".join(n.lines("name")): " ".join(n.lines("meta")) for n in doc.nodes()}


def _inside(inner, outer) -> bool:
    return (
        outer.x < inner.x
        and inner.right < outer.right
        and outer.y < inner.y
        and inner.bottom < outer.bottom
    )


def _apart(a, b) -> bool:
    return a.right <= b.x or b.right <= a.x or a.bottom <= b.y or b.bottom <= a.y


def test_the_example_has_three_drawings_and_no_warnings():
    result = _compile(EXAMPLE, EstimatedTextLayout())

    assert [(d.key, d.label) for d in result.drawings] == [
        ("context-mangahub", "Context"),
        ("containers-mangahub", "Containers"),
        ("components-backend", "Backend"),
    ]
    assert result.warnings == ()


def test_the_context_has_two_people_the_system_and_an_external_one(context):
    assert _type_lines(context) == {
        "Reader": "[Person]",
        "Admin": "[Person]",
        "MangaHub": "[Software System]",
        "AniList API": "[Software System, External]",
    }
    assert context.boundaries() == []
    assert " ".join(context.node("mangahub").lines("desc")) == (
        "Lets readers track manga, get new-chapter alerts and discuss it."
    )
    assert " ".join(context.node("anilist").lines("desc")) == "Public manga metadata service."


def test_the_context_has_three_arrows_with_their_labels(context):
    assert len(context.edges()) == 3
    assert _labels(context) == {
        "reader->mangahub": "Searches manga, tracks progress and chats using [TUI client]",
        "admin->mangahub": "Publishes new chapter counts using [Release CLI]",
        "mangahub->anilist": "Builds its seed catalog from, offline and once [GraphQL over HTTPS]",
    }


def test_the_context_reads_left_to_right_with_reader_above_admin(context):
    # The user's choice, not the reference's: it puts the people on top.
    n = context.node
    assert n("reader").bottom <= n("admin").y
    assert max(n("reader").right, n("admin").right) <= n("mangahub").x
    assert n("mangahub").right <= n("anilist").x


def test_the_backend_has_six_components_and_three_neighbours(backend):
    assert _type_lines(backend) == {
        "TUI client": "[Container: Go, tview]",
        "Release CLI": "[Container: Go]",
        "Catalog service": "[Container: Go, gRPC]",
        "identity": "[Component: JWT, bcrypt]",
        "library": "[Component: Gin, SQLite]",
        "sync": "[Component: TCP server]",
        "notification": "[Component: UDP server]",
        "discussion": "[Component: WebSocket]",
        "catalog": "[Component: Gin, gRPC client]",
    }
    descriptions = {
        " ".join(n.lines("name")): " ".join(n.lines("desc"))
        for n in backend.nodes()
        if n.kind == "component"
    }
    assert descriptions == {
        "identity": "Logs users in and verifies tokens on every protocol.",
        "library": "Adds manga and records reading progress.",
        "sync": "Pushes progress to the user's other sessions.",
        "notification": "Records UDP subscribers and sends new-chapter alerts.",
        "discussion": "Runs chat rooms and replays recent chat on join.",
        "catalog": "Searches manga and runs chapter releases.",
    }


def test_the_backend_has_ten_arrows_with_their_labels(backend):
    assert len(backend.edges()) == 10
    assert _labels(backend) == {
        "tui->identity": "Logs in using [HTTP]",
        "tui->library": "Updates progress using [HTTP]",
        "sync->tui": "Pushes progress updates to [TCP :9090]",
        "notification->tui": "Sends new-chapter alerts to [UDP :9091]",
        "tui->discussion": "Chats in rooms using [WebSocket /ws]",
        "library->sync": "Publishes progress events via [ProgressPublisher port]",
        "library->catalog_api": "Looks up manga via [Catalog port]",
        "release->catalog_api": "Publishes a chapter release via [HTTP, admin JWT]",
        "catalog_api->notification": "Announces releases via [ChapterNotifier port]",
        "catalog_api->catalog": "Queries and updates manga using [gRPC :9092]",
    }


def test_the_backend_boundary_is_inside_mangahubs_and_holds_only_its_components(backend):
    outer, inner = backend.boundary("mangahub"), backend.boundary("backend")
    assert (outer.lines("meta"), inner.lines("meta")) == (
        ["[Software System]"],
        ["[Container: Go, Gin]"],
    )
    assert _inside(inner, outer)
    for node in backend.nodes():
        assert _inside(node, outer), node.id
        assert _inside(node, inner) if node.kind == "component" else _apart(node, inner), node.id


def test_the_backend_view_is_arranged_as_in_the_reference(backend):
    n = backend.node
    components = [c for c in backend.nodes() if c.kind == "component"]
    assert all(n("tui").right <= c.x for c in components)
    assert n("release").bottom <= backend.boundary("backend").y
    assert backend.boundary("backend").bottom <= n("catalog").y
    column = [n(id) for id in ("identity", "library", "sync", "notification", "discussion")]
    assert all(a.bottom <= b.y for a, b in zip(column, column[1:]))
    assert n("library").right <= n("catalog_api").x


def test_the_tui_client_has_eight_components_and_the_backend(tui_client):
    components = {" ".join(n.lines("name")) for n in tui_client.nodes() if n.kind == "component"}
    assert components == {
        "Shell", "Library model", "Screens", "Partner screens",
        "API client", "Dispatcher", "Session", "Sync client",
    }  # fmt: skip
    assert [n.id for n in tui_client.nodes() if n.kind != "component"] == ["backend"]
    outer, inner = tui_client.boundary("mangahub"), tui_client.boundary("tui")
    assert _inside(inner, outer)
    assert all(_inside(n, inner) for n in tui_client.nodes() if n.kind == "component")
    assert _inside(tui_client.node("backend"), outer)
    assert _apart(tui_client.node("backend"), inner)


def test_the_tui_client_has_twelve_arrows_with_their_labels(tui_client):
    assert len(tui_client.edges()) == 12
    assert _labels(tui_client) == {
        "shell->screens": "Shows and routes keys to",
        "shell->partner_screens": "Shows (F4 to F6)",
        "screens->library_model": "Sets entries and applies events in",
        "screens->api_client": "Calls the backend via",
        "dispatcher->screens": "Applies updates on the UI goroutine to",
        "api_client->session": "Reads the token and session ID from",
        "session->sync_client": "Starts and stops on login and logout",
        "sync_client->dispatcher": "Hands progress events to",
        "partner_screens->dispatcher": "Hands alerts and chat to",
        "partner_screens->backend": "Receives alerts and chats over [UDP :9091, WS /ws]",
        "sync_client->backend": "Authenticates and receives events over [TCP :9090]",
        "api_client->backend": "Calls the REST API over [HTTP :8080]",
    }


def _crosses(points, x, y, right, bottom) -> bool:
    """Whether the path enters the box by more than the SVG's rounding."""
    return any(
        min(p[0], q[0]) < right - 0.1
        and max(p[0], q[0]) > x + 0.1
        and min(p[1], q[1]) < bottom - 0.1
        and max(p[1], q[1]) > y + 0.1
        for p, q in zip(points, points[1:])
    )


@pytest.mark.parametrize(
    ("path", "key"),
    [
        (EXAMPLE, "context-mangahub"),
        (EXAMPLE, "containers-mangahub"),
        (EXAMPLE, "components-backend"),
        (TUI_CLIENT, "components-tui"),
    ],
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_no_arrow_runs_through_a_box_or_under_another_arrows_label(path, key):
    # The gaps are tuned to real text widths, so this runs with the real layout only.
    result = _compile(path, EstimatedTextLayout())
    assert result.warnings == ()
    doc = parse_svg(result.drawing(key).svg)

    for edge in doc.edges():
        name = f"{edge.source}->{edge.target}"
        for node in doc.nodes():
            assert not _crosses(edge.points, node.x, node.y, node.right, node.bottom), (name, node.id)
        for other, label in doc.labels().items():
            x, y, w, h = label_rect(label)
            assert other == name or not _crosses(edge.points, x, y, x + w, y + h), (name, other)

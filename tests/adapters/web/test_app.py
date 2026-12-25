import json
import threading
import time
from pathlib import Path

import anyio
import httpx2
import pytest

from vellum.bootstrap import build_compile_diagram

EXAMPLE = (Path(__file__).parents[3] / "examples" / "mangahub.c4").read_text(encoding="utf-8")
SOURCE = (Path(__file__).parents[2] / "fixtures" / "mangahub-no-views.c4").read_text(
    encoding="utf-8"
)


def test_the_playground_is_html(client):
    response = client.get("/playground")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_example_returns_the_source(client):
    assert client.get("/example").json() == {"source": EXAMPLE}


def test_mangahub_compiles_to_svg_with_a_summary(client):
    response = client.post("/compile", json={"source": SOURCE})

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"drawings", "warnings"}
    assert body["warnings"] == []
    context, drawing = body["drawings"]
    assert (context["key"], context["label"]) == ("context-mangahub", "Context")
    assert set(drawing) == {"key", "label", "svg", "summary"}
    assert (drawing["key"], drawing["label"]) == ("containers-mangahub", "Containers")
    assert "<svg" in drawing["svg"]
    assert drawing["summary"] == {
        "people": 2, "systems": 1, "containers": 7, "relationships": 8, "components": 0
    }


def test_compile_sends_a_drawing_per_view_from_the_widest(client):
    source = 'person a "A"\nsystem s "S"\na -> s "uses"\nview context s\nview landscape\n'

    body = client.post("/compile", json={"source": source}).json()

    assert [(d["key"], d["label"]) for d in body["drawings"]] == [
        ("landscape", "Landscape"), ("context-s", "Context")
    ]
    assert set(body) == {"drawings", "warnings"}


def test_a_warning_carries_the_position_of_its_relationship(client):
    source = 'person a "A" x: 0 y: 0\nperson b "B" x: 300 y: 0\nperson c "C" x: 600 y: 0\na -> c "x" from=right to=left\n'

    warning = client.post("/compile", json={"source": source}).json()["warnings"][0]

    assert warning == {
        "message": "arrow a -> c crosses 'b'",
        "line": 4,
        "col": 1,
        "length": 6,
        "snippet": 'a -> c "x" from=right to=left\n^^^^^^',
    }


def test_unknown_element_is_a_422_with_its_position(client):
    response = client.post("/compile", json={"source": 'person a "A"\na -> b "uses"\n'})

    assert response.status_code == 422
    [error] = response.json()["errors"]
    assert set(error) == {
        "message", "line", "col", "length", "snippet", "suggestion", "suggestion_line", "hint"
    }
    assert (error["line"], error["col"], error["length"]) == (2, 6, 1)
    assert error["message"] == "unknown element 'b'"


def test_a_misspelt_declaration_is_one_error_with_its_references_as_notes(client):
    source = SOURCE.replace('container catalog "', 'container catalo "')

    response = client.post("/compile", json={"source": source})

    assert response.status_code == 422
    body = response.json()
    [error] = body["errors"]
    assert (error["line"], error["col"], error["length"]) == (21, 13, 6)
    assert error["message"] == "3 references use 'catalog', not 'catalo'"
    assert (error["suggestion"], error["hint"]) == ("catalog", "rename it 'catalog'")
    note = "declared as 'catalo' on line 21"
    assert body["notes"] == [
        {"message": note, "line": 27, "col": 46, "length": 7},
        {"message": note, "line": 37, "col": 12, "length": 7},
        {"message": note, "line": 39, "col": 1, "length": 7},
    ]


@pytest.mark.parametrize("body", [b"not json", b'{"src": "x"}', b"[]"])
def test_a_bad_body_is_a_400(client, body):
    response = client.post("/compile", content=body, headers={"content-type": "application/json"})

    assert response.status_code == 400
    assert response.json()["errors"][0]["line"] == 0


def test_a_lone_surrogate_in_the_source_still_gets_a_drawing(client):
    body = b'{"source": "person a \\"\\ud800\\""}'

    response = client.post("/compile", content=body, headers={"content-type": "application/json"})

    assert response.status_code == 200
    assert "<svg" in response.json()["drawings"][0]["svg"]


def test_a_source_over_50_kb_is_a_413_with_one_error(client):
    response = client.post("/compile", json={"source": "x" * (50 * 1024 + 1)})

    assert response.status_code == 413
    [error] = response.json()["errors"]
    assert (error["message"], error["line"], error["col"]) == ("the source is over 50 KB", 0, 0)


def test_a_source_of_50_kb_is_compiled(client):
    response = client.post("/compile", json={"source": "x" * (50 * 1024)})

    assert response.status_code == 422


def test_a_source_of_50_kb_is_compiled_however_json_escapes_it(client):
    body = b'{"source": "' + b"\\u0078" * (50 * 1024) + b'"}'

    response = client.post("/compile", content=body)

    assert response.status_code == 422


def test_an_oversized_body_is_refused_before_it_is_all_read(client):
    sent = 0

    def body():
        nonlocal sent
        for _ in range(100):
            sent += 1
            yield b"x" * 64 * 1024

    async def post():
        chunks = body()

        async def receive():
            return {"type": "http.request", "body": next(chunks), "more_body": True}

        messages = []

        async def send(message):
            messages.append(message)

        scope = {
            "type": "http",
            "method": "POST",
            "path": "/compile",
            "raw_path": b"/compile",
            "query_string": b"",
            "root_path": "",
            "headers": [],
        }
        await client.app(scope, receive, send)
        return messages

    messages = anyio.run(post)

    assert messages[0]["status"] == 413
    assert sent < 10


class _SlowCompiler:
    """Records how many compiles run at once."""

    def __init__(self):
        self._real = build_compile_diagram()
        self._lock = threading.Lock()
        self._running = 0
        self.slow = False
        self.peak = 0

    def execute(self, source):
        if self.slow:
            with self._lock:
                self._running += 1
                self.peak = max(self.peak, self._running)
            time.sleep(0.05)
            with self._lock:
                self._running -= 1
        return self._real.execute(source)


def test_two_compiles_run_at_once_and_the_others_wait(make_app):
    compiler = _SlowCompiler()
    app = make_app(compile_diagram=compiler)
    compiler.slow = True
    statuses = []

    async def post_all():
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://test") as client:

            async def post():
                response = await client.post("/compile", json={"source": 'person a "A"'})
                statuses.append(response.status_code)

            async with anyio.create_task_group() as tasks:
                for _ in range(8):
                    tasks.start_soon(post)

    anyio.run(post_all)

    assert statuses == [200] * 8
    assert compiler.peak == 2


def test_language_lists_the_container_shape(client):
    language = client.get("/language").json()

    assert "container" in language["statements"]
    shape = next(a for a in language["attributes"]["container"] if a["name"] == "shape")
    assert shape["choices"] == ["box", "terminal", "browser", "database"]


def test_language_carries_the_examples(client):
    language = client.get("/language").json()

    tech = next(a for a in language["attributes"]["container"] if a["name"] == "tech")
    shape = next(a for a in language["attributes"]["container"] if a["name"] == "shape")
    assert tech == {"name": "tech", "choices": None, "example": '"Go, Gin"'}
    assert shape["example"] is None
    assert language["placement"]["gap_example"] == "230"
    assert language["placement"]["axis_examples"] == ["right-of tui", "below tui"]
    assert language["placement"]["coordinate_examples"] == ["120", "400"]


def test_language_carries_blocks_and_placement_statements(client):
    language = client.get("/language").json()

    assert language["blocks"] == {
        "open": "{",
        "close": "}",
        "holds": {"container": ["component"], "system": ["container"], "group": ["person", "system"]},
    }
    assert language["placement"]["statements"] == ["person", "container", "component", "system"]


def test_the_playground_tests_use_the_language_reference_as_served(client):
    # web/test/completion.test.ts reads this copy; regenerate it when the reference changes.
    fixture = Path(__file__).parents[3] / "web" / "test" / "language.json"

    assert json.loads(fixture.read_text(encoding="utf-8")) == client.get("/language").json()


@pytest.mark.parametrize("name", ["mangahub", "shop", "clinic"])
def test_example_by_name_returns_that_landing_example(client, name):
    source = (Path(__file__).parents[3] / "examples" / f"{name}.c4").read_text(encoding="utf-8")

    assert client.get("/example", params={"name": name}).json() == {"source": source}


@pytest.mark.parametrize("name", ["shop", "clinic"])
def test_an_example_other_than_mangahub_draws_every_kind_of_diagram(client, name):
    source = client.get("/example", params={"name": name}).json()["source"]

    compiled = client.post("/compile", json={"source": source}).json()

    kinds = [drawing["key"].split("-")[0] for drawing in compiled["drawings"]]
    assert kinds == ["landscape", "context", "containers", "components"]
    assert compiled["warnings"] == []


@pytest.mark.parametrize("name", ["bad", "hero", "nope"])
def test_example_by_another_name_is_not_found(client, name):
    assert client.get("/example", params={"name": name}).status_code == 404


def test_each_broken_statement_is_its_own_error(client):
    source = SOURCE.replace("container catalog ", "contaner catalog ").replace(
        "admin   -> release", "admin   - release"
    )

    response = client.post("/compile", json={"source": source})

    assert response.status_code == 422
    errors = response.json()["errors"]
    assert [(e["line"], e["col"], e["message"]) for e in errors] == [
        (21, 3, "unknown keyword 'contaner'"),
        (31, 9, "unexpected character '-'"),
    ]

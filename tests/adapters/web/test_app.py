"""Smoke test of the FastAPI playground with the real use case wired in."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog
from vellum.adapters.web.app import create_app
from vellum.bootstrap import build_compile_diagram

SOURCE = (Path(__file__).parents[3] / "examples" / "mangahub.c4").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def client():
    app = create_app(build_compile_diagram(), SOURCE, AntlrLanguageCatalog().describe())
    return TestClient(app)


def test_index_is_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_example_returns_the_source(client):
    assert client.get("/example").json() == {"source": SOURCE}


def test_mangahub_compiles_to_svg_with_a_summary(client):
    response = client.post("/compile", json={"source": SOURCE})

    assert response.status_code == 200
    body = response.json()
    assert "<svg" in body["svg"]
    assert body["warnings"] == []
    assert body["summary"] == {"people": 2, "systems": 1, "containers": 7, "relationships": 8}


def test_unknown_element_is_a_422_with_its_position(client):
    response = client.post("/compile", json={"source": 'person a "A"\na -> b "uses"\n'})

    assert response.status_code == 422
    [error] = response.json()["errors"]
    assert set(error) == {"message", "line", "col", "snippet", "suggestion"}
    assert (error["line"], error["col"]) == (2, 6)
    assert error["message"] == "unknown element 'b'"


@pytest.mark.parametrize("body", [b"not json", b'{"src": "x"}', b"[]"])
def test_a_bad_body_is_a_400(client, body):
    response = client.post("/compile", content=body, headers={"content-type": "application/json"})

    assert response.status_code == 400
    assert response.json()["errors"][0]["line"] == 0


def test_language_lists_the_container_shape(client):
    language = client.get("/language").json()

    assert "container" in language["statements"]
    shape = next(a for a in language["attributes"]["container"] if a["name"] == "shape")
    assert shape["choices"] == ["box", "terminal", "browser", "database"]

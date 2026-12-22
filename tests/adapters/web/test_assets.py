"""Built frontend files: pages link the content-hashed names from the build's
manifest, hashed files are cached for good, everything else revalidates."""

import json
import re

import pytest
from fastapi.testclient import TestClient

from vellum.adapters.web.app import STATIC

IMMUTABLE = "public, max-age=31536000, immutable"

MANIFEST = {
    "landing/main.js": "landing/main-LANDJS01.js",
    "landing/main.css": "landing/main-LANDCS01.css",
    "playground/main.js": "playground/main-PLAYJS01.js",
    "playground/main.css": "playground/main-PLAYCS01.css",
    "docs/main.js": "docs/main-DOCSJS01.js",
    "docs/main.css": "docs/main-DOCSCS01.css",
}

PAGE_ASSETS = [
    ("/", ["landing/main.js", "landing/main.css"]),
    ("/playground", ["playground/main.js", "playground/main.css"]),
    ("/docs", ["docs/main.js", "docs/main.css"]),
    ("/no-such-page", ["docs/main.css"]),
]


def _dist_links(html: str) -> list[str]:
    return re.findall(r'(?:src|href)="/static/dist/([^"]+)"', html)


@pytest.fixture(scope="module")
def built(make_app, tmp_path_factory):
    dist = tmp_path_factory.mktemp("dist")
    for hashed in MANIFEST.values():
        (dist / hashed).parent.mkdir(parents=True, exist_ok=True)
        (dist / hashed).write_text("/* built */")
    (dist / "chunks").mkdir()
    (dist / "chunks" / "chunk-CHUNK001.js").write_text("export {};")
    (dist / "manifest.json").write_text(json.dumps(MANIFEST))
    return TestClient(make_app(dist=dist))


@pytest.fixture(scope="module")
def unbuilt(make_app, tmp_path_factory):
    return TestClient(make_app(dist=tmp_path_factory.mktemp("unbuilt") / "dist"))


@pytest.mark.parametrize(("path", "logical"), PAGE_ASSETS)
def test_pages_link_the_hashed_names_from_the_manifest(built, path, logical):
    assert sorted(_dist_links(built.get(path).text)) == sorted(MANIFEST[name] for name in logical)


@pytest.mark.parametrize(("path", "logical"), PAGE_ASSETS)
def test_without_a_manifest_pages_link_the_logical_names(unbuilt, path, logical):
    assert sorted(_dist_links(unbuilt.get(path).text)) == sorted(logical)


def test_without_a_build_a_bundle_gets_the_404_page(unbuilt):
    response = unbuilt.get("/static/dist/playground/main.js")

    assert response.status_code == 404
    assert 'data-page="not-found"' in response.text


@pytest.mark.parametrize("name", [*MANIFEST.values(), "chunks/chunk-CHUNK001.js"])
def test_hashed_files_are_cached_for_good(built, name):
    response = built.get(f"/static/dist/{name}")

    assert response.status_code == 200
    assert response.headers["cache-control"] == IMMUTABLE


def test_the_manifest_itself_revalidates(built):
    assert built.get("/static/dist/manifest.json").headers["cache-control"] == "no-cache"


@pytest.mark.parametrize(
    "path",
    ["/", "/playground", "/docs", "/no-such-page", "/static/favicon.svg", "/static/og.png"],
)
def test_pages_and_unhashed_files_revalidate(built, path):
    response = built.get(path)

    assert response.headers["cache-control"] == "no-cache"
    if path.startswith("/static/"):
        assert "etag" in response.headers


def test_the_500_page_revalidates(make_app):
    app = make_app()

    @app.get("/boom")
    def boom():
        raise RuntimeError("boom")

    response = TestClient(app, raise_server_exceptions=False).get("/boom")

    assert response.status_code == 500
    assert response.headers["cache-control"] == "no-cache"


@pytest.mark.skipif(
    not (STATIC / "dist" / "manifest.json").exists(), reason="the frontend is not built"
)
@pytest.mark.parametrize(("path", "logical"), PAGE_ASSETS)
def test_the_real_build_serves_every_file_a_page_links(client, path, logical):
    links = _dist_links(client.get(path).text)

    assert len(links) == len(logical)
    for link in links:
        response = client.get(f"/static/dist/{link}")
        assert response.status_code == 200, link
        assert response.headers["cache-control"] == IMMUTABLE


@pytest.mark.xfail(strict=True, reason="the manifest is read once at start-up")
def test_a_rebuild_reaches_a_running_server(make_app, tmp_path):
    dist = tmp_path / "dist"
    client = TestClient(make_app(dist=dist))
    assert "/static/dist/landing/main.js" in client.get("/").text

    (dist / "landing").mkdir(parents=True)
    (dist / "landing" / "main-REBUILT1.js").write_text("/* rebuilt */")
    (dist / "manifest.json").write_text(json.dumps({**MANIFEST, "landing/main.js": "landing/main-REBUILT1.js"}))

    assert "/static/dist/landing/main-REBUILT1.js" in client.get("/").text
    assert client.get("/static/dist/landing/main-REBUILT1.js").headers["cache-control"] == IMMUTABLE

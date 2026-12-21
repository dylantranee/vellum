"""The 404 and 500 pages and brand assets (pages track).

Copy and sizes come from docs/design.md ("404 and 500", "Favicon", "Link
preview") and the Align404Lost, Align500Torn and BrandFavicon boards.
"""

import re
import struct

import pytest
from fastapi.testclient import TestClient

from vellum.bootstrap import REPO_URL


def _png_size(body: bytes) -> tuple[int, int]:
    assert body[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", body[16:24])


@pytest.fixture(scope="module")
def failing_client(make_app):
    app = make_app()

    @app.get("/boom")
    def boom():
        raise RuntimeError("boom")

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.xfail(strict=True, reason="red")
def test_the_404_page_says_the_page_does_not_exist_and_offers_the_playground(client):
    response = client.get("/no/such/page")

    assert response.status_code == 404
    html = response.text
    assert "<h1>This page doesn't exist</h1>" in html
    assert "The link may be old, or the address has a typo." in html
    assert re.search(r'<a class="button primary" href="/playground">Go to the playground</a>', html)
    assert re.search(r'<svg[^>]*role="img"[^>]*aria-label="Vel, the Vellum mascot, looking around, lost"', html)


@pytest.mark.xfail(strict=True, reason="red")
def test_an_unhandled_error_serves_the_static_500_page(failing_client):
    response = failing_client.get("/boom")

    assert response.status_code == 500
    assert response.headers["content-type"].startswith("text/html")
    html = response.text
    assert "<title>Server error - Vellum</title>" in html
    assert "<h1>The server hit an error</h1>" in html
    assert "Your source is saved in this browser. Reload to try again." in html
    assert re.search(r"<button[^>]*>Reload</button>", html)
    assert re.search(r'<svg[^>]*role="img"[^>]*aria-label="Vel, the Vellum mascot, torn across the middle and worried"', html)


@pytest.mark.xfail(strict=True, reason="red")
def test_the_500_page_makes_no_requests(failing_client):
    html = failing_client.get("/boom").text

    assert "src=" not in html
    assert "@import" not in html and "url(" not in html
    # <link> may only carry data: URLs (the icon), so nothing is fetched.
    for href in re.findall(r"<link[^>]*\shref=\"([^\"]*)\"", html):
        assert href.startswith("data:")
    # Links only navigate when clicked: the nav pill's own pages and the repository.
    anchors = set(re.findall(r"<a[^>]*\shref=\"([^\"]*)\"", html))
    assert anchors == {"/", "/playground", "/docs", REPO_URL}
    assert "<style>" in html and "<svg" in html
    assert re.search(r'<link rel="icon"[^>]*href="data:image/svg\+xml', html)


@pytest.mark.xfail(strict=True, reason="red")
def test_the_500_page_has_the_site_nav(failing_client):
    html = failing_client.get("/boom").text

    assert '<nav class="site-nav" aria-label="Site">' in html
    assert 'aria-label="Vellum on GitHub"' in html


@pytest.mark.xfail(strict=True, reason="red")
@pytest.mark.parametrize(
    ("path", "size"),
    [
        ("/static/favicon-16.png", (16, 16)),
        ("/static/apple-touch-icon.png", (180, 180)),
        ("/static/og.png", (1200, 630)),
    ],
)
def test_each_brand_image_is_a_png_of_its_size(client, path, size):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert _png_size(response.content) == size


@pytest.mark.xfail(strict=True, reason="red")
def test_the_favicon_is_vel_outlined(client):
    response = client.get("/static/favicon.svg")

    assert response.status_code == 200
    svg = response.text
    # Vel's sheet and folded corner (the nav mark), not the old blue box with an arrow.
    assert "M72 36 H150 L184 70" in svg
    assert "M150 36 V60" in svg
    assert "1168BD" not in svg.upper()

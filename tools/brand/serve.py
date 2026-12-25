"""Serve the pages the brand images are rendered from (not part of the site).

    .venv/bin/python tools/brand/serve.py 5052

builds the real app with ``vellum.bootstrap.build_app`` and adds two private
routes on this process only:

- ``/_brand/og``: the 1200 x 630 link preview (docs/design.md, "Link preview"),
  rendered to ``static/og.png``.
- ``/_brand/icon/{size}``: the favicon at ``size`` px on a ``size`` square,
  rendered to ``static/favicon-16.png`` (16) and ``static/apple-touch-icon.png``
  (180, on white since iOS fills transparency with black).

Take the screenshots with ``tools/brand/render.sh``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import uvicorn
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from markupsafe import Markup

from vellum.bootstrap import _examples, build_app, build_compile_diagram

HERE = Path(__file__).resolve().parent
WEB = HERE.parents[1] / "vellum" / "adapters" / "web"
TEMPLATES = WEB / "templates"
FAVICON = WEB / "static" / "favicon.svg"


def main(port: int) -> None:
    app = build_app()
    templates = Jinja2Templates(directory=[HERE, TEMPLATES])
    hero = build_compile_diagram().execute(_examples()["hero"])

    @app.get("/_brand/og", response_class=HTMLResponse)
    def og(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(request, "og.html.j2", {"svg": Markup(hero.drawings[-1].svg)})

    @app.get("/_brand/icon/{size}", response_class=HTMLResponse)
    def icon(size: int) -> HTMLResponse:
        ground = "background:white;" if size >= 180 else "background:transparent;"
        svg = FAVICON.read_text(encoding="utf-8").replace(
            "<svg ", f'<svg width="{size}" height="{size}" style="display:block" ', 1
        )
        return HTMLResponse(f'<!doctype html><body style="margin:0;{ground}">{svg}</body>')

    # The private routes must come before the /static mount and the 404 handler.
    app.router.routes.insert(0, app.router.routes.pop())
    app.router.routes.insert(0, app.router.routes.pop())
    uvicorn.run(app, host="127.0.0.1", port=port)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5052)

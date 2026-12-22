"""FastAPI adapter: the Vellum site and its JSON API.

Pages, rendered per request from ``templates/`` with Jinja2:

- ``GET /`` the landing page, ``GET /playground`` the playground, ``GET /docs``
  the language reference.
- Any unknown path (including a missing ``/static/*`` file) gets the HTML 404
  page; an unhandled exception gets ``static/500.html``, a fully static file read
  once at start-up.
- Pages link the built frontend through the ``asset("landing/main.js")`` template
  helper, by the hashed names in ``static/dist/manifest.json``, re-read when a
  rebuild changes it (see ``assets``). Pages and un-hashed files are sent ``no-cache``.

JSON:

- ``GET /example`` answers ``{"source": "..."}``; ``?name=shop`` picks one of the
  landing examples (the playground's Examples menu), 404 for any other name.
- ``GET /language`` answers the ``LanguageReference`` as JSON.
- ``POST /compile`` takes ``{"source": "..."}`` and answers 200
  ``{"drawings": [{"key", "label", "svg", "summary": {"people", "systems", "containers",
  "relationships", "components"}}], "warnings": [{"message", "line", "col", "length", "snippet"}]}``,
  422 ``{"errors": [{"message", "line", "col", "length", "snippet", "suggestion", "suggestion_line",
  "hint"}], "notes": [{"message", "line", "col", "length"}]}``,
  400 with one such error for a bad body, or 413 with one for a source over
  ``MAX_SOURCE_KB``. A lone surrogate in the source is read as U+FFFD.

Slow inputs (the landing examples' drawings, the rendered docs) are computed
once here, in ``create_app``. The use case, sources and settings are injected;
this module never imports ``vellum.bootstrap`` or another adapter.
"""

from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.templating import Jinja2Templates
from markupsafe import Markup

from vellum.adapters.web.assets import REVALIDATE, CachedStaticFiles, Manifest
from vellum.adapters.web.docs import render_docs
from vellum.application.compile_diagram import CompileDiagram
from vellum.application.dto import DiagramError, LanguageReference

HERE = Path(__file__).resolve().parent
STATIC = HERE / "static"
TEMPLATES = HERE / "templates"

# The examples by stem, in the order of the playground's menu.
EXAMPLES = {"mangahub": "MangaHub", "shop": "Online shop", "newsletter": "Newsletter"}
# The landing page's cards, one per kind of diagram: (stem, kind, what it shows, key
# of the drawing).
LANDING_CARDS = (
    ("shop", "System Landscape Diagram", "Every person and system, and how they connect.", "landscape"),
    (
        "newsletter",
        "System Context Diagram",
        "One system, the people who use it and the systems it talks to.",
        "context-news",
    ),
    ("shop", "Container Diagram", "The apps, services and databases inside one system.", "containers-shop"),
    ("mangahub", "Component Diagram", "The parts inside one container.", "components-backend"),
)
# "One model, every level": the example whose views it shows, and each view's tab
# and drawing key.
LANDING_LEVELS = "mangahub"
LANDING_LEVEL_TABS = (
    ("Context", "context-mangahub"),
    ("Containers", "containers-mangahub"),
    ("Components", "components-backend"),
)
# The example whose compile error the landing page shows, by stem.
LANDING_MISTAKE = "bad"

# Far above any real diagram: examples/mangahub.c4 is about 5 KB.
MAX_SOURCE_KB = 200


def _unplaced_error(message: str) -> dict:
    return asdict(DiagramError(message, 0, 0))


_BAD_BODY = _unplaced_error('expected a JSON body {"source": "..."}')
_TOO_LARGE = _unplaced_error(f"the source is over {MAX_SOURCE_KB} KB")


def _well_formed(source: str) -> str:
    """``source`` with each lone surrogate, which JSON can carry but UTF-8
    cannot, replaced by U+FFFD."""
    return source.encode("utf-16", "surrogatepass").decode("utf-16", "replace")


def _drawing(compile_diagram: CompileDiagram, source: str, key: str = "diagram") -> Markup:
    result = compile_diagram.execute(source)
    if result.errors:
        raise ValueError(f"a landing example does not compile: {result.errors[0]}")
    return Markup(result.drawing(key).svg)


def _first_error(compile_diagram: CompileDiagram, source: str) -> DiagramError:
    result = compile_diagram.execute(source)
    if not result.errors:
        raise ValueError("the landing mistake example compiles; it must show an error")
    return result.errors[0]


def _corrected(source: str, error: DiagramError) -> str:
    """``source`` with the error's token replaced by its suggestion: the source
    before the typo, which the mistake clip draws dimmed."""
    if not error.suggestion or not error.length:
        raise ValueError("the landing mistake example's error must carry a suggestion")
    lines = source.split("\n")
    line, start = lines[error.line - 1], error.col - 1
    lines[error.line - 1] = line[:start] + error.suggestion + line[start + error.length :]
    return "\n".join(lines)


def _underlined(error: DiagramError) -> tuple[str, str, str]:
    """The error's source line split around the span it covers: (before, span,
    after). The span is the snippet's caret run (the compiler's own token span),
    or the identifier at the error's column when the snippet has no carets."""
    line, _, carets = error.snippet.partition("\n")
    start, length = carets.find("^"), carets.count("^")
    if start < 0:
        start = error.col - 1
        length = len(re.match(r"\w*", line[start:]).group())
    return line[:start], line[start : start + length], line[start + length :]


def create_app(
    compile_diagram: CompileDiagram,
    example_source: str,
    language: LanguageReference,
    *,
    examples: dict[str, str],
    docs_markdown: str,
    version: str,
    repo_url: str,
    dist: Path = STATIC / "dist",
) -> FastAPI:
    app = FastAPI(title="Vellum", docs_url=None, redoc_url=None, openapi_url=None)
    language_json = asdict(language)
    templates = Jinja2Templates(directory=TEMPLATES)
    manifest = Manifest(dist)
    templates.env.globals["asset"] = manifest.url
    server_error_page = (STATIC / "500.html").read_bytes()

    mistake = _first_error(compile_diagram, examples[LANDING_MISTAKE])
    landing = {
        "blocks": language.blocks,
        "hero": {"source": examples["hero"], "svg": _drawing(compile_diagram, examples["hero"])},
        "examples": [
            {
                "stem": stem,
                "title": kind,
                "text": text,
                "svg": _drawing(compile_diagram, examples[stem], key),
                "view": key,
            }
            for stem, kind, text, key in LANDING_CARDS
        ],
        "example_sources": {stem: examples[stem] for stem in EXAMPLES},
        "levels": {
            "source": examples[LANDING_LEVELS],
            "drawings": [
                {"label": label, "svg": _drawing(compile_diagram, examples[LANDING_LEVELS], key)}
                for label, key in LANDING_LEVEL_TABS
            ],
        },
        "mistake": {
            "name": f"{LANDING_MISTAKE}.c4",
            "source": examples[LANDING_MISTAKE],
            "error": mistake,
            "line": _underlined(mistake),
            "drawing": _drawing(
                compile_diagram, _corrected(examples[LANDING_MISTAKE], mistake)
            ),
        },
    }
    docs_page = render_docs(docs_markdown, repo_url)

    def page(request: Request, template: str, name: str, status_code: int = 200, **context) -> HTMLResponse:
        return templates.TemplateResponse(
            request,
            template,
            {"version": version, "repo_url": repo_url, "page": name, **context},
            status_code=status_code,
            headers={"Cache-Control": REVALIDATE},
        )

    @app.get("/", response_class=HTMLResponse)
    def landing_page(request: Request) -> HTMLResponse:
        return page(request, "landing.html.j2", "landing", **landing)

    playground_examples = [{"stem": stem, "title": title} for stem, title in EXAMPLES.items()]

    @app.get("/playground", response_class=HTMLResponse)
    def playground_page(request: Request) -> HTMLResponse:
        return page(request, "playground.html.j2", "playground", examples=playground_examples)

    @app.get("/docs", response_class=HTMLResponse)
    def docs(request: Request) -> HTMLResponse:
        return page(request, "docs.html.j2", "docs", docs=docs_page)

    @app.get("/example")
    def example(name: str | None = None) -> Response:
        if name is None:
            return JSONResponse({"source": example_source})
        if name not in EXAMPLES:
            return JSONResponse({"message": f"no example named {name!r}"}, status_code=404)
        return JSONResponse({"source": examples[name]})

    @app.get("/language")
    def describe_language() -> dict:
        return language_json

    @app.post("/compile")
    async def compile_source(request: Request) -> JSONResponse:
        try:
            body = await request.json()
        except ValueError:
            body = None
        if not isinstance(body, dict) or not isinstance(body.get("source"), str):
            return JSONResponse({"errors": [_BAD_BODY]}, status_code=400)
        source = _well_formed(body["source"])
        if len(source.encode("utf-8")) > MAX_SOURCE_KB * 1024:
            return JSONResponse({"errors": [_TOO_LARGE]}, status_code=413)
        result = await run_in_threadpool(compile_diagram.execute, source)
        if result.errors:
            return JSONResponse(
                {
                    "errors": [asdict(e) for e in result.errors],
                    "notes": [asdict(n) for n in result.notes],
                },
                status_code=422,
            )
        return JSONResponse(
            {
                "drawings": [asdict(d) for d in result.drawings],
                "warnings": [asdict(w) for w in result.warnings],
            }
        )

    # Status 404 only: a 405 on GET /compile stays JSON. A missing /static/* file
    # gets this page too, on purpose.
    async def not_found(request: Request, _exc: Exception) -> HTMLResponse:
        return page(request, "404.html.j2", "not-found", status_code=404)

    async def server_error(_request: Request, _exc: Exception) -> Response:
        return Response(
            server_error_page,
            status_code=500,
            media_type="text/html",
            headers={"Cache-Control": REVALIDATE},
        )

    app.add_exception_handler(404, not_found)
    app.add_exception_handler(Exception, server_error)

    app.mount("/static/dist", CachedStaticFiles(directory=dist, manifest=manifest))
    app.mount("/static", CachedStaticFiles(directory=STATIC), name="static")
    return app

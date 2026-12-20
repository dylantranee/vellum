"""FastAPI adapter: the live playground.

- ``GET /`` serves ``static/index.html``; ``/static`` serves the rest.
- ``GET /example`` answers ``{"source": "..."}``.
- ``GET /language`` answers the ``LanguageReference`` as JSON.
- ``POST /compile`` takes ``{"source": "..."}`` and answers 200
  ``{"svg", "warnings", "summary": {"people", "systems", "containers",
  "relationships"}}``, 422 ``{"errors": [{"message", "line", "col", "snippet",
  "suggestion"}]}``, or 400 with one such error for a bad body.

The use case and the language reference are injected; this module never
imports ``vellum.bootstrap`` or another adapter.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from vellum.application.compile_diagram import CompileDiagram
from vellum.application.dto import LanguageReference

STATIC = Path(__file__).resolve().parent / "static"

_BAD_BODY = {
    "message": 'expected a JSON body {"source": "..."}',
    "line": 0,
    "col": 0,
    "snippet": "",
    "suggestion": None,
}


def create_app(
    compile_diagram: CompileDiagram,
    example_source: str,
    language: LanguageReference,
) -> FastAPI:
    app = FastAPI(title="Vellum playground", docs_url=None, redoc_url=None, openapi_url=None)
    language_json = asdict(language)

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html", media_type="text/html")

    @app.get("/example")
    def example() -> dict:
        return {"source": example_source}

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
        result = await run_in_threadpool(compile_diagram.execute, body["source"])
        if result.errors:
            return JSONResponse(
                {"errors": [asdict(e) for e in result.errors]}, status_code=422
            )
        return JSONResponse(
            {
                "svg": result.svg,
                "warnings": list(result.warnings),
                "summary": asdict(result.summary) if result.summary else None,
            }
        )

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app

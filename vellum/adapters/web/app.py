"""Flask adapter: the live playground.

``POST /compile`` takes ``{"source": "..."}`` and answers either
``{"svg": "...", "warnings": [...]}`` or
``{"errors": [{"message", "line", "col", "snippet", "suggestion"}]}``.
The use case is injected; this module never imports ``vellum.bootstrap``.
"""

from __future__ import annotations

import json
from dataclasses import asdict

from flask import Flask, Response, jsonify, request

from vellum.adapters.web.page import render_page
from vellum.application.compile_diagram import CompileDiagram


def create_app(compile_diagram: CompileDiagram, example_source: str = "") -> Flask:
    app = Flask(__name__)
    page = render_page(json.dumps(example_source))

    @app.get("/")
    def index() -> Response:
        return Response(page, mimetype="text/html")

    @app.post("/compile")
    def compile_source():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("source"), str):
            error = {
                "message": 'expected a JSON body {"source": "..."}',
                "line": 0,
                "col": 0,
                "snippet": "",
                "suggestion": None,
            }
            return jsonify(errors=[error]), 400
        result = compile_diagram.execute(body["source"])
        if result.errors:
            return jsonify(errors=[asdict(e) for e in result.errors]), 422
        return jsonify(svg=result.svg, warnings=list(result.warnings))

    return app

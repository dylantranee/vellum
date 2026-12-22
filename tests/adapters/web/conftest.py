"""Fixtures for the web adapter: the app as ``vellum.bootstrap.build_app`` wires it,
with the real use case, the shipped examples and ``docs/language.md``.

``make_app(**overrides)`` builds another app with some ``create_app`` arguments
replaced, for tests that need their own markdown or examples.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog
from vellum.adapters.web.app import create_app
from vellum.bootstrap import (
    DOCS,
    REPO_URL,
    _example_source,
    _examples,
    build_compile_diagram,
)


@pytest.fixture(scope="session")
def make_app():
    def make(**overrides):
        arguments = {
            "compile_diagram": build_compile_diagram(),
            "example_source": _example_source(),
            "language": AntlrLanguageCatalog().describe(),
            "examples": _examples(),
            "docs_markdown": DOCS.read_text(encoding="utf-8"),
            "version": "0.1.0",
            "repo_url": REPO_URL,
        }
        arguments.update(overrides)
        return create_app(**arguments)

    return make


@pytest.fixture(scope="session")
def app(make_app):
    return make_app()


@pytest.fixture(scope="session")
def client(app):
    return TestClient(app)

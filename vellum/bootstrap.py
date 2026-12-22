"""Composition root: wires adapters and use cases."""

from __future__ import annotations

from importlib.metadata import version
from importlib.resources import files

from vellum.adapters.antlr.catalog import AntlrLanguageCatalog
from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.cli.main import run
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.adapters.web.app import create_app
from vellum.adapters.web.server import run as run_server
from vellum.application.check_diagram import CheckDiagram
from vellum.application.compile_diagram import CompileDiagram

# Links to examples/*.c4 and docs/language.md, shipped as package data.
EXAMPLES = files("vellum").joinpath("examples")
EXAMPLE = EXAMPLES.joinpath("mangahub.c4")
DOCS = files("vellum").joinpath("docs", "language.md")

# A placeholder until the public repository exists; the one place it is written.
REPO_URL = "https://github.com/dylantranee/vellum"


def build_compile_diagram() -> CompileDiagram:
    return CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=EstimatedTextLayout(),
        renderer=SvgSceneRenderer(),
    )


def build_check_diagram() -> CheckDiagram:
    return CheckDiagram(parser=AntlrModelSourceParser(), text_layout=EstimatedTextLayout())


def _example_source() -> str:
    return EXAMPLE.read_text(encoding="utf-8")


def _examples() -> dict[str, str]:
    """Every shipped example by stem: mangahub, hero, levels, shop, blog and bad."""
    return {
        entry.name.removesuffix(".c4"): entry.read_text(encoding="utf-8")
        for entry in EXAMPLES.iterdir()
        if entry.name.endswith(".c4")
    }


def build_app():
    return create_app(
        build_compile_diagram(),
        _example_source(),
        AntlrLanguageCatalog().describe(),
        examples=_examples(),
        docs_markdown=DOCS.read_text(encoding="utf-8"),
        version=version("vellum"),
        repo_url=REPO_URL,
    )


def serve(host: str, port: int) -> None:
    run_server(build_app(), host, port)


def main(argv: list[str] | None = None) -> int:
    return run(argv, build_compile_diagram(), serve, check_diagram=build_check_diagram())

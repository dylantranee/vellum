"""Composition root: wires adapters and use cases."""

from __future__ import annotations

from pathlib import Path

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.cli.main import run
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.adapters.web.app import create_app
from vellum.application.check_diagram import CheckDiagram
from vellum.application.compile_diagram import CompileDiagram

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "mangahub.c4"


def build_compile_diagram() -> CompileDiagram:
    return CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=EstimatedTextLayout(),
        renderer=SvgSceneRenderer(),
    )


def build_check_diagram() -> CheckDiagram:
    return CheckDiagram(parser=AntlrModelSourceParser(), text_layout=EstimatedTextLayout())


def _example_source() -> str:
    try:
        return EXAMPLE.read_text(encoding="utf-8")
    except OSError:
        return ""


def serve(host: str, port: int) -> None:
    create_app(build_compile_diagram(), _example_source()).run(host=host, port=port)


def main(argv: list[str] | None = None) -> int:
    return run(argv, build_compile_diagram(), serve, check_diagram=build_check_diagram())

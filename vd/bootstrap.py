"""Composition root: wires adapters and use cases."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from vd.adapters.antlr.parser import AntlrModelSourceParser
from vd.adapters.svg.renderer import SvgSceneRenderer
from vd.adapters.text.estimated import EstimatedTextLayout
from vd.application.compile_diagram import CompileDiagram


def build_compile_diagram() -> CompileDiagram:
    return CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=EstimatedTextLayout(),
        renderer=SvgSceneRenderer(),
    )


def main(argv: list[str] | None = None) -> int:
    # Minimal entry point; the CLI adapter (phase 4) replaces this argument handling.
    args = argparse.ArgumentParser(prog="vd")
    sub = args.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="compile a .vd file to SVG")
    build.add_argument("source", type=Path)
    build.add_argument("-o", "--output", type=Path)
    ns = args.parse_args(argv)

    result = build_compile_diagram().execute(ns.source.read_text(encoding="utf-8"))
    if result.errors:
        for e in result.errors:
            print(f"{ns.source}:{e.line}:{e.col}: {e.message}", file=sys.stderr)
        return 1
    assert result.svg is not None
    if ns.output:
        ns.output.write_text(result.svg, encoding="utf-8")
    else:
        sys.stdout.write(result.svg)
    return 0

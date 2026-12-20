"""Command-line adapter: ``vd build`` and ``vd serve``.

The use case and the server launcher are injected by the composition root,
so this module never imports ``vd.bootstrap`` or another adapter.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from vd.application.compile_diagram import CompileDiagram

DEFAULT_PORT = 5000


def run(
    argv: list[str] | None,
    compile_diagram: CompileDiagram,
    serve: Callable[[str, int], None],
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    out = stdout or sys.stdout
    err = stderr or sys.stderr
    ns = _parser().parse_args(argv)
    if ns.command == "build":
        return _build(ns.source, ns.output, compile_diagram, out, err)
    serve(ns.host, ns.port)
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vd", description="C4 diagram DSL to SVG")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="compile a .vd file to SVG")
    build.add_argument("source", type=Path)
    build.add_argument("-o", "--output", type=Path, help="output file (default: stdout)")
    serve = sub.add_parser("serve", help="start the live playground")
    serve.add_argument("--port", type=int, default=DEFAULT_PORT)
    serve.add_argument("--host", default="127.0.0.1")
    return parser


def _build(
    source: Path,
    output: Path | None,
    compile_diagram: CompileDiagram,
    out: TextIO,
    err: TextIO,
) -> int:
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as e:
        print(f"vd: cannot read {source}: {e.strerror}", file=err)
        return 2
    result = compile_diagram.execute(text)
    if result.errors:
        for e in result.errors:
            print(f"{source}:{e.line}:{e.col}: error: {e.message}", file=err)
            if e.snippet:
                print(e.snippet, file=err)
            if e.suggestion:
                print(f"  did you mean '{e.suggestion}'?", file=err)
        return 1
    for warning in result.warnings:
        print(f"{source}: warning: {warning}", file=err)
    assert result.svg is not None
    if output is None:
        out.write(result.svg)
    else:
        output.write_text(result.svg, encoding="utf-8")
    return 0

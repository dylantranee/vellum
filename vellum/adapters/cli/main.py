"""Command-line adapter: ``vellum build``, ``vellum check`` and ``vellum serve``.

The use cases and the server launcher are injected by the composition root,
so this module never imports ``vellum.bootstrap`` or another adapter.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from vellum.application.check_diagram import CheckDiagram
from vellum.application.compile_diagram import CompileDiagram

# 5000 is taken by AirPlay Receiver on macOS.
DEFAULT_PORT = 5050


def run(
    argv: list[str] | None,
    compile_diagram: CompileDiagram,
    serve: Callable[[str, int], None],
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
    check_diagram: CheckDiagram | None = None,
) -> int:
    out = stdout or sys.stdout
    err = stderr or sys.stderr
    ns = _parser().parse_args(argv)
    if ns.command == "build":
        return _build(ns.source, ns.output, compile_diagram, out, err)
    if ns.command == "check":
        assert check_diagram is not None, "vellum check needs a CheckDiagram"
        return _check(ns.source, check_diagram, err)
    serve(ns.host, ns.port)
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vellum", description="C4 diagram DSL to SVG")
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="compile a .c4 file to SVG")
    build.add_argument("source", type=Path)
    build.add_argument("-o", "--output", type=Path, help="output file (default: stdout)")
    check = sub.add_parser("check", help="validate a .c4 file without writing SVG")
    check.add_argument("source", type=Path)
    serve = sub.add_parser("serve", help="start the live playground")
    serve.add_argument("--port", type=int, default=DEFAULT_PORT)
    serve.add_argument("--host", default="127.0.0.1")
    return parser


def _read(source: Path, err: TextIO) -> str | None:
    try:
        return source.read_text(encoding="utf-8")
    except OSError as e:
        print(f"vellum: cannot read {source}: {e.strerror}", file=err)
        return None
    except UnicodeDecodeError:
        print(f"vellum: cannot read {source}: not UTF-8 text", file=err)
        return None


def _report(source: Path, errors, warnings, err: TextIO, notes=()) -> None:
    for e in errors:
        print(f"{source}:{e.line}:{e.col}: error: {e.message}", file=err)
        if e.snippet:
            print(e.snippet, file=err)
        if e.hint:
            print(f"  {e.hint}", file=err)
        elif e.suggestion:
            where = f" (line {e.suggestion_line})" if e.suggestion_line else ""
            print(f"  did you mean '{e.suggestion}'{where}?", file=err)
    for n in notes:
        print(f"{source}:{n.line}:{n.col}: note: {n.message}", file=err)
    for w in warnings:
        where = f":{w.line}:{w.col}" if w.line else ""
        print(f"{source}{where}: warning: {w.message}", file=err)
        if w.snippet:
            print(w.snippet, file=err)


def _check(source: Path, check_diagram: CheckDiagram, err: TextIO) -> int:
    text = _read(source, err)
    if text is None:
        return 2
    result = check_diagram.execute(text)
    _report(source, result.errors, result.warnings, err, result.notes)
    return 1 if result.errors else 0


def _build(
    source: Path,
    output: Path | None,
    compile_diagram: CompileDiagram,
    out: TextIO,
    err: TextIO,
) -> int:
    text = _read(source, err)
    if text is None:
        return 2
    result = compile_diagram.execute(text)
    _report(source, result.errors, result.warnings, err, result.notes)
    if result.errors:
        return 1
    assert result.svg is not None
    if output is None:
        out.write(result.svg)
    else:
        output.write_text(result.svg, encoding="utf-8")
    return 0

"""The use cases and the server launcher are injected by the composition root,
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
from vellum.application.dto import Drawing

# 5000 is taken by AirPlay Receiver on macOS.
DEFAULT_PORT = 5050

OTHER_FORMATS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf"}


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
        return _build(ns.source, ns.output, ns.view, compile_diagram, out, err)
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
    build.add_argument("-o", "--output", type=Path, help="output file, or a directory for several views (default: stdout)")
    build.add_argument("--view", metavar="KEY", help="draw one view, e.g. context-shop")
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
    view: str | None,
    compile_diagram: CompileDiagram,
    out: TextIO,
    err: TextIO,
) -> int:
    if output is not None and output.suffix.lower() in OTHER_FORMATS and not output.is_dir():
        svg = output.with_suffix(".svg")
        print(f"vellum: cannot write {output}: build only draws SVG; try -o {svg}", file=err)
        return 2
    text = _read(source, err)
    if text is None:
        return 2
    result = compile_diagram.execute(text)
    _report(source, result.errors, result.warnings, err, result.notes)
    if result.errors:
        return 1
    drawings = result.drawings
    if view is not None:
        drawings = tuple(d for d in drawings if d.key == view)
        if not drawings:
            _list_views(f"{source} has no view '{view}'", result.drawings, err)
            return 2
    if len(drawings) > 1:
        if output is None or not _is_directory(output):
            problem = f"{source} has {len(drawings)} views; pick one with --view, or write them all with -o DIR"
            _list_views(problem, drawings, err)
            return 2
        return _write_all(drawings, output, source.stem, err)
    [drawing] = drawings
    if output is None:
        out.write(drawing.svg)
        return 0
    try:
        output.write_text(drawing.svg, encoding="utf-8")
    except OSError as e:
        return _cannot_write(output, e, err)
    return 0


def _is_directory(output: Path) -> bool:
    """A new path counts unless it is named like an SVG file."""
    return output.is_dir() or (not output.exists() and output.suffix.lower() != ".svg")


def _list_views(problem: str, drawings: tuple[Drawing, ...], err: TextIO) -> None:
    print(f"vellum: {problem}", file=err)
    for drawing in drawings:
        print(f"  {drawing.key}", file=err)


def _write_all(drawings: tuple[Drawing, ...], directory: Path, stem: str, err: TextIO) -> int:
    seen: dict[str, str] = {}
    for drawing in drawings:
        other = seen.setdefault(drawing.key.lower(), drawing.key)
        if other != drawing.key:
            print(
                f"vellum: {other} and {drawing.key} differ only in case; pick one with --view",
                file=err,
            )
            return 2
    try:
        directory.mkdir(parents=True, exist_ok=True)
        for drawing in drawings:
            (directory / f"{stem}-{drawing.key}.svg").write_text(drawing.svg, encoding="utf-8")
    except OSError as e:
        return _cannot_write(directory, e, err)
    return 0


def _cannot_write(output: Path, error: OSError, err: TextIO) -> int:
    print(f"vellum: cannot write {output}: {error.strerror}", file=err)
    return 2

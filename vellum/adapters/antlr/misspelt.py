"""The rule is in docs/internals.md, "When errors are reported"."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace

from vellum.adapters.antlr.diagnostics import only_id, snippet
from vellum.application.dto import DiagramError, DiagramNote, SourceSpan


@dataclass(frozen=True)
class UnknownReference:
    name: str
    error: DiagramError


def _on_lines(errors: list[DiagramError]) -> str:
    lines = sorted({e.line for e in errors})
    if len(lines) == 1:
        return f"on line {lines[0]}"
    return f"on lines {', '.join(map(str, lines[:-1]))} and {lines[-1]}"


def _uses(count: int, name: str) -> str:
    return f"1 reference uses '{name}'" if count == 1 else f"{count} references use '{name}'"


def blame_declarations(
    errors: list[DiagramError],
    unknown: list[UnknownReference],
    spans: dict[str, SourceSpan],
    references: Counter[str],
    source: str,
) -> tuple[list[DiagramError], list[DiagramNote]]:
    """``spans`` and ``references`` are keyed by declared id."""
    by_name: dict[str, list[DiagramError]] = {}
    for reference in unknown:
        by_name.setdefault(reference.name, []).append(reference.error)
    matches = {name: only_id(name, spans) for name in by_name}
    claimed = Counter(d for d in matches.values() if d is not None)
    notes: list[DiagramNote] = []
    for name, reported in by_name.items():
        declared = matches[name]
        if declared is None or claimed[declared] > 1:
            errors = _grouped(name, reported, errors, notes)
            continue
        span = spans[declared]
        col = span.col + 1
        if len(reported) < 2 or references[declared]:
            note = f"used as '{name}' {_on_lines(reported)}"
            notes.append(DiagramNote(note, span.line, col, span.length))
            errors = _grouped(name, reported, errors, notes)
            continue
        blamed = {id(e) for e in reported}
        errors = [e for e in errors if id(e) not in blamed]
        errors.append(
            DiagramError(
                f"{_uses(len(reported), name)}, not '{declared}'",
                span.line,
                col,
                snippet(source, span.line, col, span.length),
                suggestion=name,
                length=span.length,
                hint=f"rename it '{name}'",
            )
        )
        note = f"declared as '{declared}' on line {span.line}"
        notes.extend(DiagramNote(note, e.line, e.col, e.length) for e in reported)
    return errors, notes


def _grouped(
    name: str, reported: list[DiagramError], errors: list[DiagramError], notes: list[DiagramNote]
) -> list[DiagramError]:
    """One error at the first use, and a note at each of the others."""
    if len(reported) < 2:
        return errors
    first, *others = sorted(reported, key=lambda e: (e.line, e.col))
    notes.extend(DiagramNote(e.message, e.line, e.col, e.length) for e in others)
    one = replace(first, message=f"{first.message}, used {len(reported)} times")
    dropped = {id(e) for e in others}
    return [one if e is first else e for e in errors if id(e) not in dropped]

"""Error polish: source snippets with carets, and "did you mean" suggestions."""

from __future__ import annotations

import difflib
from collections.abc import Iterable


def snippet(source: str, line: int, col: int, length: int) -> str:
    """The 1-based ``line`` of ``source`` with carets under ``length`` chars
    starting at the 1-based ``col``."""
    lines = source.splitlines()
    if not 1 <= line <= len(lines):
        return ""
    return f"{lines[line - 1]}\n{' ' * (col - 1)}{'^' * max(length, 1)}"


def suggest(word: str, candidates: Iterable[str]) -> str | None:
    matches = difflib.get_close_matches(word, list(candidates), n=1, cutoff=0.6)
    return matches[0] if matches else None

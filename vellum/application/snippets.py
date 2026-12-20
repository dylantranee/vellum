"""Source snippets for errors: the offending line with carets under a span."""

from __future__ import annotations


def snippet(source: str, line: int, col: int, length: int) -> str:
    """The 1-based ``line`` of ``source`` with carets under ``length`` chars
    starting at the 1-based ``col``."""
    lines = source.splitlines()
    if not 1 <= line <= len(lines):
        return ""
    return f"{lines[line - 1]}\n{' ' * (col - 1)}{'^' * max(length, 1)}"

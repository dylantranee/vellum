"""Source snippets for errors: the offending line with carets under a span."""

from __future__ import annotations


def snippet(source: str, line: int, col: int, length: int) -> str:
    """The 1-based ``line`` of ``source`` with carets under ``length`` chars
    starting at the 1-based ``col``."""
    lines = source.split("\n")
    if not 1 <= line <= len(lines):
        return ""
    text = lines[line - 1].removesuffix("\r")
    return f"{text}\n{' ' * (col - 1)}{'^' * max(length, 1)}"


def line_offsets(source: str) -> list[int]:
    """The offset in ``source`` at which each line starts."""
    return [0, *(i + 1 for i, char in enumerate(source) if char == "\n")]

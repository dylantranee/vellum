from __future__ import annotations

from functools import lru_cache


@lru_cache(maxsize=1)
def source_lines(source: str) -> tuple[str, ...]:
    """Split once for all the errors in ``source``."""
    return tuple(text.removesuffix("\r") for text in source.split("\n"))


def snippet(source: str, line: int, col: int, length: int) -> str:
    """``line`` and ``col`` are 1-based."""
    lines = source_lines(source)
    if not 1 <= line <= len(lines):
        return ""
    return f"{lines[line - 1]}\n{' ' * (col - 1)}{'^' * max(length, 1)}"


def line_offsets(source: str) -> list[int]:
    return [0, *(i + 1 for i, char in enumerate(source) if char == "\n")]

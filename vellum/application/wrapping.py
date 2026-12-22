"""Line breaks for descriptions and labels."""

from __future__ import annotations

from vellum.application.ports import TextLayout


def has_lone_word(lines: list[str]) -> bool:
    return len(lines) > 1 and any(" " not in line for line in lines)


def wrap_in_company(text: TextLayout, paragraph: str, max_width: float, size: float) -> list[str]:
    """``paragraph`` wrapped as ``text`` does it, unless that leaves a word alone on
    a line: then broken elsewhere, in as many lines, so that the fewest words are
    alone and the lines are as even as they can be."""
    lines = text.wrap(paragraph, max_width, size)
    words = paragraph.split()
    if not has_lone_word(lines) or any(text.measure(w, size) > max_width for w in words):
        return lines
    # best[i]: the cost of words[i:] and where its first line ends.
    best: list[tuple[tuple[int, int, float], int]] = [((0, 0, 0.0), 0)] * (len(words) + 1)
    for i in reversed(range(len(words))):
        options = []
        for j in range(i + 1, len(words) + 1):
            slack = max_width - text.measure(" ".join(words[i:j]), size)
            if slack < 0:
                break
            count, alone, ragged = best[j][0]
            options.append(((count + 1, alone + (j == i + 1), ragged + slack**2), j))
        best[i] = min(options)
    out, i = [], 0
    while i < len(words):
        j = best[i][1]
        out.append(" ".join(words[i:j]))
        i = j
    return out

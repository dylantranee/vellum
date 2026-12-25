from __future__ import annotations

import difflib
from collections.abc import Iterable

from vellum.application.snippets import snippet

__all__ = ["either", "only_id", "snippet", "suggest", "suggest_id"]


def either(words: Iterable[str]) -> str:
    words = list(words)
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} or {words[-1]}"


def suggest(word: str, candidates: Iterable[str]) -> str | None:
    matches = difflib.get_close_matches(word, list(candidates), n=1, cutoff=0.6)
    return matches[0] if matches else None


def suggest_id(word: str, declared: Iterable[str]) -> str | None:
    """Stricter than ``suggest``: people name things alike, as in "backend" and "backend_db"."""
    return next(iter(_near_ids(word, declared)), None)


def only_id(word: str, declared: Iterable[str]) -> str | None:
    """None when another id is just as close."""
    near = _near_ids(word, declared)
    if len(near) > 1 and _closeness(word, near[0]) == _closeness(word, near[1]):
        return None
    return near[0] if near else None


def _near_ids(word: str, declared: Iterable[str]) -> list[str]:
    most = max(1, len(word) // 3)
    close = difflib.get_close_matches(word, list(declared), n=3, cutoff=0.6)
    return [id for id in close if _typos(word, id) <= most]


def _typos(word: str, other: str) -> int:
    """Letters added, left out or changed, and neighbours swapped."""
    before: list[int] = []
    row = list(range(len(other) + 1))
    for i, letter in enumerate(word, 1):
        before, last, row = row, before, [i]
        for j, wanted in enumerate(other, 1):
            cost = min(before[j] + 1, row[j - 1] + 1, before[j - 1] + (letter != wanted))
            if i > 1 and j > 1 and letter == other[j - 2] and word[i - 2] == wanted:
                cost = min(cost, last[j - 2] + 1)
            row.append(cost)
    return row[-1]


def _closeness(word: str, candidate: str) -> float:
    matcher = difflib.SequenceMatcher()
    matcher.set_seqs(candidate, word)
    return matcher.ratio()

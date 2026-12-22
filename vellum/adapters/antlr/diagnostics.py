"""Error polish: "did you mean" suggestions (snippets come from the application)."""

from __future__ import annotations

import difflib
from collections.abc import Iterable

from vellum.application.snippets import snippet

__all__ = ["either", "only_suggestion", "snippet", "suggest"]


def either(words: Iterable[str]) -> str:
    """``words`` as "a", "a or b" or "a, b or c"."""
    words = list(words)
    return words[0] if len(words) == 1 else f"{', '.join(words[:-1])} or {words[-1]}"


def suggest(word: str, candidates: Iterable[str]) -> str | None:
    matches = difflib.get_close_matches(word, list(candidates), n=1, cutoff=0.6)
    return matches[0] if matches else None


def only_suggestion(word: str, candidates: Iterable[str]) -> str | None:
    """``suggest``'s match, or None when another candidate is just as close."""
    candidates = list(candidates)
    matches = difflib.get_close_matches(word, candidates, n=2, cutoff=0.6)
    if len(matches) == 2 and _closeness(word, matches[0]) == _closeness(word, matches[1]):
        return None
    return matches[0] if matches else None


def _closeness(word: str, candidate: str) -> float:
    matcher = difflib.SequenceMatcher()
    matcher.set_seqs(candidate, word)
    return matcher.ratio()

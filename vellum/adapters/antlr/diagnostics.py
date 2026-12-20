"""Error polish: "did you mean" suggestions (snippets come from the application)."""

from __future__ import annotations

import difflib
from collections.abc import Iterable

from vellum.application.snippets import snippet

__all__ = ["snippet", "suggest"]


def suggest(word: str, candidates: Iterable[str]) -> str | None:
    matches = difflib.get_close_matches(word, list(candidates), n=1, cutoff=0.6)
    return matches[0] if matches else None

"""The Docs page from ``docs/language.md``: markdown-it-py turns the markdown into
HTML, and each ``##`` heading becomes an entry in the contents with its id.

``render_docs`` drops the markdown's ``#`` heading (the template says "Language
reference") and rewrites relative links: ``../examples/mangahub.c4`` goes to
``/playground`` and any other ``../path`` to ``{repo_url}/blob/main/path``.

A stub from the scaffold; the pages track builds it test-first.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from markupsafe import Markup


@dataclass(frozen=True)
class DocsPage:
    html: Markup
    contents: list[tuple[str, str]] = field(default_factory=list)


def render_docs(markdown: str, repo_url: str) -> DocsPage:
    return DocsPage(html=Markup(""), contents=[])

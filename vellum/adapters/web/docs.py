"""The Docs page from ``docs/language.md``: markdown-it-py turns the markdown into
HTML, and each ``##`` heading becomes an entry in the contents with its id.

``render_docs`` drops the markdown's ``#`` heading (the template says "Language
reference") and rewrites relative links: ``../examples/mangahub.c4`` goes to
``/playground`` and any other ``../path`` to ``{repo_url}/blob/main/path``.
Each table is wrapped in a focusable ``div.table-scroll``, so it can scroll
sideways on a phone (docs/design.md, "Docs") and be scrolled by keyboard.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt
from markupsafe import Markup

PLAYGROUND_EXAMPLE = "../examples/mangahub.c4"


@dataclass(frozen=True)
class DocsPage:
    html: Markup
    contents: list[tuple[str, str]] = field(default_factory=list)


def _slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def _link(href: str, repo_url: str) -> str:
    if href == PLAYGROUND_EXAMPLE:
        return "/playground"
    if href.startswith("../"):
        return f"{repo_url}/blob/main/{href.removeprefix('../')}"
    return href


def render_docs(markdown: str, repo_url: str) -> DocsPage:
    md = MarkdownIt("commonmark").enable("table")
    tokens = md.parse(markdown)
    contents: list[tuple[str, str]] = []
    kept = []
    skip_title = False
    for token in tokens:
        if token.type == "heading_open" and token.tag == "h1":
            skip_title = True
            continue
        if skip_title:
            skip_title = token.type != "heading_close"
            continue
        if token.type == "heading_open" and token.tag == "h2":
            index = len(kept)
            kept.append(token)
            continue
        if token.type == "inline":
            for child in token.children or []:
                if child.type == "link_open":
                    child.attrSet("href", _link(str(child.attrGet("href")), repo_url))
            if kept and kept[-1].type == "heading_open" and kept[-1].tag == "h2":
                id_ = _slug(token.content)
                kept[index].attrSet("id", id_)
                contents.append((id_, token.content))
        kept.append(token)

    html = md.renderer.render(kept, md.options, {})
    html = html.replace("<table>", '<div class="table-scroll" tabindex="0">\n<table>')
    html = html.replace("</table>", "</table>\n</div>")
    return DocsPage(html=Markup(html), contents=contents)

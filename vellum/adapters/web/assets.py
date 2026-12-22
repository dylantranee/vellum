"""The built frontend's file names and the static files' caching.

``make web-build`` writes ``static/dist/`` with content-hashed names and
``dist/manifest.json``, which maps each logical name (``"landing/main.js"``) to
its hashed file (``"landing/main-K5ETTP5E.js"``). A hashed file never changes,
so browsers may keep it for good; every other file, and every page, revalidates
with its ETag on each load, so a rebuild shows at once.

Without a manifest (the frontend not built) pages link the logical names, which
404, so the playground shows its "not built yet" notice and nothing is cached.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

IMMUTABLE = "public, max-age=31536000, immutable"
REVALIDATE = "no-cache"
MANIFEST = "manifest.json"

_log = logging.getLogger(__name__)


def load_manifest(dist: Path) -> dict[str, str] | None:
    try:
        text = (dist / MANIFEST).read_text(encoding="utf-8")
    except FileNotFoundError:
        _log.warning("%s has no %s; run `make web-build` to build the frontend", dist, MANIFEST)
        return None
    return json.loads(text)


def asset_url(manifest: dict[str, str] | None, name: str) -> str:
    """The URL of the built file ``name`` ("landing/main.js")."""
    return f"/static/dist/{name if manifest is None else manifest[name]}"


class CachedStaticFiles(StaticFiles):
    """Static files whose responses carry ``Cache-Control``: ``IMMUTABLE`` when
    ``hashed`` (but never for the manifest), ``REVALIDATE`` otherwise."""

    def __init__(self, *, directory: Path, hashed: bool) -> None:
        super().__init__(directory=directory, check_dir=False)
        self.hashed = hashed

    def file_response(
        self,
        full_path: str | os.PathLike[str],
        stat_result: os.stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        response = super().file_response(full_path, stat_result, scope, status_code)
        immutable = self.hashed and Path(full_path).name != MANIFEST
        response.headers["Cache-Control"] = IMMUTABLE if immutable else REVALIDATE
        return response

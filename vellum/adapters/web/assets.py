"""The built frontend's file names and the static files' caching.

``make web-build`` writes ``static/dist/`` with content-hashed names and
``dist/manifest.json``, which maps each logical name (``"landing/main.js"``) to
its hashed file (``"landing/main-K5ETTP5E.js"``). A hashed file never changes,
so browsers may keep it for good; every other file, and every page, revalidates
with its ETag on each load.

The manifest is read at start-up and again whenever its modification time
changes, so a rebuild reaches a running server, whose pages would otherwise link
files the build deleted. Without a manifest (the frontend not built) pages link
the logical names, which 404, so the playground shows its "not built yet"
notice; nothing in ``dist/`` is then cached for good.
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


class Manifest:
    def __init__(self, dist: Path) -> None:
        self._path = dist / MANIFEST
        self._stamp: int | None = None
        self._names: dict[str, str] | None = None
        if self.names() is None:
            _log.warning("%s is missing; run `make web-build` to build the frontend", self._path)

    def names(self) -> dict[str, str] | None:
        try:
            stamp = self._path.stat().st_mtime_ns
        except FileNotFoundError:
            self._stamp = self._names = None
            return None
        if stamp != self._stamp:
            self._names = json.loads(self._path.read_text(encoding="utf-8"))
            self._stamp = stamp
        return self._names

    def url(self, name: str) -> str:
        """The URL of the built file ``name`` ("landing/main.js")."""
        names = self.names()
        return f"/static/dist/{name if names is None else names[name]}"


class CachedStaticFiles(StaticFiles):
    """Static files whose responses carry ``Cache-Control``: ``IMMUTABLE`` for
    the files of a build that has a ``manifest`` (but not the manifest itself),
    ``REVALIDATE`` for the rest. A missing folder serves nothing."""

    def __init__(self, *, directory: Path, manifest: Manifest | None = None) -> None:
        super().__init__(directory=directory, check_dir=False)
        self.manifest = manifest

    async def check_config(self) -> None:
        if Path(self.directory).exists():
            await super().check_config()

    def file_response(
        self,
        full_path: str | os.PathLike[str],
        stat_result: os.stat_result,
        scope: Scope,
        status_code: int = 200,
    ) -> Response:
        response = super().file_response(full_path, stat_result, scope, status_code)
        immutable = (
            self.manifest is not None
            and self.manifest.names() is not None
            and Path(full_path).name != MANIFEST
        )
        response.headers["Cache-Control"] = IMMUTABLE if immutable else REVALIDATE
        return response

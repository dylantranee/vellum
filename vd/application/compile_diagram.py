"""Use case: compile vd source text to SVG."""

from __future__ import annotations

from vd.application.dto import CompileResult
from vd.application.ports import ModelSourceParser, SceneRenderer, TextLayout


class CompileDiagram:
    def __init__(
        self,
        parser: ModelSourceParser,
        text_layout: TextLayout,
        renderer: SceneRenderer,
    ) -> None:
        self._parser = parser
        self._text = text_layout
        self._renderer = renderer

    def execute(self, source: str) -> CompileResult:
        raise NotImplementedError

from __future__ import annotations

from typing import Protocol

from vellum.application.dto import LanguageReference, ParsedDiagram
from vellum.domain.layout.scene import Scene


class ModelSourceParser(Protocol):
    def parse(self, source: str) -> ParsedDiagram:
        """Raises ``SourceError`` for syntax errors and model invariant violations."""
        ...


class LanguageCatalog(Protocol):
    def describe(self) -> LanguageReference:
        ...


class SceneRenderer(Protocol):
    def render(self, scene: Scene) -> str:
        """The SVG must honour docs/svg-contract.md."""
        ...


class TextLayout(Protocol):
    def measure(self, text: str, font_size: float, bold: bool = False) -> float:
        ...

    def wrap(
        self, text: str, max_width: float, font_size: float, bold: bool = False
    ) -> list[str]:
        """Greedy. A word wider than ``max_width`` stays whole on its own line or is broken
        between characters, as the adapter chooses."""
        ...

"""Port fakes. They behave like the real adapters, only simpler and predictable."""

from __future__ import annotations

from vd.domain.layout.scene import Scene


class FixedWidthTextLayout:
    """``TextLayout`` where every character is ``char_width`` px wide, whatever
    the font size or weight. Wrapping is greedy by words, like the real adapter."""

    def __init__(self, char_width: float = 10.0) -> None:
        self.char_width = char_width

    def measure(self, text: str, font_size: float, bold: bool = False) -> float:
        return len(text) * self.char_width

    def wrap(
        self, text: str, max_width: float, font_size: float, bold: bool = False
    ) -> list[str]:
        lines: list[str] = []
        current = ""
        for word in text.split():
            candidate = f"{current} {word}" if current else word
            if current and self.measure(candidate, font_size, bold) > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines


class RecordingRenderer:
    """``SceneRenderer`` that keeps the last scene and returns a stub document."""

    def __init__(self) -> None:
        self.scenes: list[Scene] = []

    def render(self, scene: Scene) -> str:
        self.scenes.append(scene)
        return "<svg xmlns=\"http://www.w3.org/2000/svg\"/>"

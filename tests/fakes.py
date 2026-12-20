"""Port fakes. They behave like the real adapters, only simpler and predictable."""

from __future__ import annotations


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


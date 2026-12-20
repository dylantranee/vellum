"""``TextLayout`` adapter that estimates glyph widths without font files."""

from __future__ import annotations

CHAR_FACTOR = 0.55
BOLD_FACTOR = 1.1


class EstimatedTextLayout:
    def measure(self, text: str, font_size: float, bold: bool = False) -> float:
        width = len(text) * font_size * CHAR_FACTOR
        return width * BOLD_FACTOR if bold else width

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

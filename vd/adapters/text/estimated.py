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
            if self.measure(word, font_size, bold) > max_width:
                # No space to break at: break the word between characters.
                if current:
                    lines.append(current)
                *full, current = self._chunks(word, max_width, font_size, bold)
                lines.extend(full)
                continue
            candidate = f"{current} {word}" if current else word
            if current and self.measure(candidate, font_size, bold) > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    def _chunks(
        self, word: str, max_width: float, font_size: float, bold: bool
    ) -> list[str]:
        """``word`` cut into pieces that each fit ``max_width`` (at least one
        character each)."""
        chunks: list[str] = []
        current = ""
        for char in word:
            if current and self.measure(current + char, font_size, bold) > max_width:
                chunks.append(current)
                current = char
            else:
                current += char
        chunks.append(current)
        return chunks

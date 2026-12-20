"""``TextLayout`` adapter that estimates glyph widths without font files."""

from __future__ import annotations

import unicodedata

CHAR_FACTOR = 0.55
WIDE_FACTOR = 1.0  # East Asian wide and full-width characters are about 1 em
BOLD_FACTOR = 1.1


def _char_factor(char: str) -> float:
    return WIDE_FACTOR if unicodedata.east_asian_width(char) in ("W", "F") else CHAR_FACTOR


class EstimatedTextLayout:
    def measure(self, text: str, font_size: float, bold: bool = False) -> float:
        width = sum(_char_factor(c) for c in text) * font_size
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

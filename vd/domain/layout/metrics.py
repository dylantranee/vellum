"""Shape metrics shared by sizing (application) and drawing (svg adapter)."""

from __future__ import annotations

NODE_PADDING = 16.0

# A person is a head circle above a rounded body; the head overlaps the body.
PERSON_HEAD_DIAMETER = 56.0
PERSON_BODY_TOP = 44.0  # body starts this far below the node's top


def body_top(shape: str) -> float:
    """Offset from the node's top to the top of the shape's text area."""
    if shape == "person":
        return PERSON_BODY_TOP
    return 0.0

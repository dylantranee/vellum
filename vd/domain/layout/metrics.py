"""Shape metrics shared by sizing (application) and drawing (svg adapter)."""

from __future__ import annotations

NODE_PADDING = 16.0

# A person is a head circle above a rounded body; the head overlaps the body.
PERSON_HEAD_DIAMETER = 56.0
PERSON_BODY_TOP = 44.0  # body starts this far below the node's top

# A terminal draws a ">_" prompt in its top-left corner, above the text.
TERMINAL_PROMPT_BAND = 20.0

# A browser draws a filled title bar (three dots, address pill) across its top.
BROWSER_TITLE_BAR = 22.0

# A database is a cylinder; its top cap is an ellipse with this vertical radius.
DATABASE_CAP_RY = 10.0


def body_top(shape: str) -> float:
    """Offset from the node's top to the top of the shape's text area."""
    if shape == "person":
        return PERSON_BODY_TOP
    if shape == "database":
        return 2 * DATABASE_CAP_RY
    if shape == "browser":
        return BROWSER_TITLE_BAR
    if shape == "terminal":
        return TERMINAL_PROMPT_BAND
    return 0.0

# An edge label's white background extends this far around its text block.
LABEL_PADDING = 4.0

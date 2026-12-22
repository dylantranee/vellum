"""Shape metrics shared by sizing (application) and drawing (svg adapter)."""

from __future__ import annotations

from math import sqrt

from vellum.domain.layout.geometry import Rect, Side

NODE_PADDING = 16.0

# A person uses c4model.com proportions for its width w: head radius 0.224w,
# body top 0.174w below the head's centre, body height 0.6w, corner radius 0.174w.
PERSON_HEAD_RADIUS = 0.224
PERSON_BODY_OFFSET = 0.174
PERSON_BODY_HEIGHT = 0.6
PERSON_CORNER_RADIUS = 0.174
PERSON_MIN_WIDTH = 180.0
PERSON_TEXT_GAP = 6.0  # space between the head and the text, and under the text


def person_body_top(w: float) -> float:
    return (PERSON_HEAD_RADIUS + PERSON_BODY_OFFSET) * w


def person_height(w: float) -> float:
    return person_body_top(w) + PERSON_BODY_HEIGHT * w


def person_text_area(w: float) -> tuple[float, float]:
    """(top, bottom) offsets from the node's top between which a person's text fits."""
    return 2 * PERSON_HEAD_RADIUS * w + PERSON_TEXT_GAP, person_height(w) - PERSON_TEXT_GAP - 4


def head_height(shape: str, w: float) -> float:
    """How far a shape's body starts below its top. Arrows meet the body, and the
    middle of the body is the shape's middle."""
    return person_body_top(w) if shape == "person" else 0.0


def outline_inset(shape: str, rect: Rect, side: Side, coord: float) -> float:
    """How far inside ``side`` of ``rect`` the shape's outline runs at ``coord``."""
    if shape != "person":
        return 0.0
    w = rect.w
    body = person_body_top(w)
    if side in (Side.TOP, Side.BOTTOM):
        inset = _corner(coord - rect.left, w, w)
        if side is Side.BOTTOM:
            return inset
        radius = PERSON_HEAD_RADIUS * w
        off = abs(coord - rect.center.x)
        head = radius - sqrt(radius**2 - off**2) if off < radius else body
        return min(head, body + inset)
    return _corner(coord - rect.top - body, rect.h - body, w)


def _corner(along: float, length: float, w: float) -> float:
    """The inset of a body's rounded corner ``along`` a side of ``length``."""
    radius = PERSON_CORNER_RADIUS * w
    reach = min(max(radius - min(along, length - along), 0.0), radius)
    return radius - sqrt(radius**2 - reach**2)


# A terminal draws a ">_" prompt in its top-left corner, above the text.
TERMINAL_PROMPT_BAND = 20.0

# A browser draws a filled title bar (three dots, address pill) across its top.
BROWSER_TITLE_BAR = 22.0

# A database is a cylinder; its top cap is an ellipse with this vertical radius.
DATABASE_CAP_RY = 10.0

# A component has the two bars of the UML component icon across its left edge.
COMPONENT_BAR_WIDTH = 22.0
COMPONENT_BAR_HEIGHT = 9.0
COMPONENT_BAR_STEP = 14.0


def body_top(shape: str) -> float:
    """Offset from the node's top to the top of the shape's text area."""
    if shape == "database":
        return 2 * DATABASE_CAP_RY
    if shape == "browser":
        return BROWSER_TITLE_BAR
    if shape == "terminal":
        return TERMINAL_PROMPT_BAND
    return 0.0

# An edge label's white background extends this far around its text block.
LABEL_PADDING = 4.0

# A system's label sits this far inside its boundary's bottom-left corner.
BOUNDARY_LABEL_INSET = 20.0

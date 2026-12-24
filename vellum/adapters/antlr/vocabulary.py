from __future__ import annotations

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.domain.model.values import COLOR_NAMES, ContainerShape, Side, ViewKind

ATTRIBUTES = {
    VellumParser.PersonDeclContext: ("person", ("desc", "color")),
    VellumParser.ContainerDeclContext: ("container", ("desc", "tech", "shape", "color")),
    VellumParser.ComponentDeclContext: ("component", ("desc", "tech", "color")),
    VellumParser.SystemDeclContext: ("system", ("desc", "color")),
    VellumParser.GroupDeclContext: ("group", ()),
    VellumParser.ThemeDeclContext: ("theme", ("color",)),
    VellumParser.RelationshipDeclContext: ("relationship", ("tech", "from", "to")),
}

VIEW_SIDES = ("from", "to")

# Attributes whose value is text in quotes; every other value is written bare.
TEXT_ATTRIBUTES = ("desc", "tech")

CHOICES = {
    VellumParser.ContainerDeclContext: {"shape": ContainerShape},
    VellumParser.RelationshipDeclContext: {"from": Side, "to": Side},
    VellumParser.ViewSidesContext: {name: Side for name in VIEW_SIDES},
}

# Words an attribute takes besides its other values.
NAMES = {"color": tuple(COLOR_NAMES)}

# An example value for each free-form attribute, as written in source (from
# examples/mangahub.c4, except the theme's), by declaration kind.
EXAMPLES = {
    VellumParser.PersonDeclContext: {"desc": '"Tracks manga and chats."', "color": "#3b7a1e"},
    VellumParser.ContainerDeclContext: {
        "desc": '"Serves the REST API."',
        "tech": '"Go, Gin"',
        "color": "#2f62b8",
    },
    VellumParser.ComponentDeclContext: {
        "desc": '"Records reading progress."',
        "tech": '"Gin, SQLite"',
        "color": "#2f62b8",
    },
    VellumParser.SystemDeclContext: {"desc": '"Stores the manga catalog."', "color": "#2f62b8"},
    VellumParser.ThemeDeclContext: {"color": "green"},
    VellumParser.RelationshipDeclContext: {"tech": '"HTTP"'},
}

# Example placement values: a gap, then one relation and one coordinate per axis in
# axis order.
GAP_EXAMPLE = "230"
AXIS_EXAMPLES = ("right-of tui", "below tui")
COORDINATE_EXAMPLES = ("120", "400")

VIEW_EXAMPLES = {
    ViewKind.LANDSCAPE: "",
    ViewKind.CONTEXT: "shop",
    ViewKind.CONTAINERS: "shop { placement }",
    ViewKind.COMPONENTS: "api { placement }",
}
HIDE_EXAMPLE = "view containers shop { hide customer }"

# The kinds that mean something else without their block.
BLOCK_MATTERS = ("system",)

PLURALS = {"person": "people"}

# The declaration kind that is not a statement keyword.
RELATIONSHIP = "relationship"

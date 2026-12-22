"""The attribute tables the parser validates with and the language catalog
describes, keyed by the generated parser's declaration contexts."""

from __future__ import annotations

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.domain.model.values import ContainerShape, Side

# Attribute names each declaration kind accepts.
ATTRIBUTES = {
    VellumParser.PersonDeclContext: ("person", ("desc", "color")),
    VellumParser.ContainerDeclContext: ("container", ("desc", "tech", "shape", "color")),
    VellumParser.ComponentDeclContext: ("component", ("desc", "tech", "color")),
    VellumParser.SystemDeclContext: ("system", ("desc", "color")),
    VellumParser.GroupDeclContext: ("group", ()),
    VellumParser.ThemeDeclContext: ("theme", ("color",)),
    VellumParser.RelationshipDeclContext: ("relationship", ("tech", "from", "to")),
}

# Attributes a side line in a view accepts.
VIEW_SIDES = ("from", "to")

# Attributes whose value is text in quotes; every other value is written bare.
TEXT_ATTRIBUTES = ("desc", "tech")

# Attributes whose value must be one of an enum's values, by declaration kind.
CHOICES = {
    VellumParser.ContainerDeclContext: {"shape": ContainerShape},
    VellumParser.RelationshipDeclContext: {"from": Side, "to": Side},
    VellumParser.ViewSidesContext: {name: Side for name in VIEW_SIDES},
}

# An example value for each free-form attribute, as written in source (from
# examples/mangahub.c4), by declaration kind.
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
    VellumParser.ThemeDeclContext: {"color": "#2f62b8"},
    VellumParser.RelationshipDeclContext: {"tech": '"HTTP"'},
}

# Example placement values: a gap, and one relation per axis in axis order.
GAP_EXAMPLE = "230"
AXIS_EXAMPLES = ("right-of tui", "below tui")

# The declaration kind that is not a statement keyword.
RELATIONSHIP = "relationship"

"""The attribute tables the parser validates with and the language catalog
describes, keyed by the generated parser's declaration contexts."""

from __future__ import annotations

from vellum.adapters.antlr.generated.VellumParser import VellumParser
from vellum.domain.model.values import ContainerShape, Side

# Attribute names each declaration kind accepts.
ATTRIBUTES = {
    VellumParser.PersonDeclContext: ("person", ("desc", "color")),
    VellumParser.ContainerDeclContext: ("container", ("desc", "tech", "shape", "color")),
    VellumParser.SystemDeclContext: ("system", ("desc", "color")),
    VellumParser.ThemeDeclContext: ("theme", ("color",)),
    VellumParser.RelationshipDeclContext: ("relationship", ("tech", "from", "to")),
}

# Attributes whose value must be one of an enum's values, by declaration kind.
CHOICES = {
    VellumParser.ContainerDeclContext: {"shape": ContainerShape},
    VellumParser.RelationshipDeclContext: {"from": Side, "to": Side},
}

# The declaration kind that is not a statement keyword.
RELATIONSHIP = "relationship"

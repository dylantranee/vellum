import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.entities import Relationship
from vd.domain.model.values import Description, ElementId, Name, Side, Technology


def eid(value: str) -> ElementId:
    return ElementId(value)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("tui"), Name("TUI client"), system=eid("mangahub"))
    model.add_container(eid("backend"), Name("Backend"), system=eid("mangahub"))
    return model


def test_a_relationship_keeps_its_description_technology_and_side_hints(model):
    model.relate(
        eid("tui"),
        eid("backend"),
        Description("Calls the API"),
        Technology("HTTP :8080"),
        from_side=Side.RIGHT,
        to_side=Side.TOP,
    )

    assert model.relationships == (
        Relationship(
            eid("tui"),
            eid("backend"),
            Description("Calls the API"),
            Technology("HTTP :8080"),
            Side.RIGHT,
            Side.TOP,
        ),
    )


def test_a_relationship_needs_no_technology_or_hints(model):
    model.relate(eid("reader"), eid("tui"), Description("Uses the terminal UI"))

    (relationship,) = model.relationships
    assert relationship.technology is None
    assert relationship.from_side is None
    assert relationship.to_side is None

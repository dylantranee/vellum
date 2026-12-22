import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.entities import Relationship
from vellum.domain.model.errors import DuplicateRelationship, SelfRelationship, UnknownElement
from vellum.domain.model.values import Description, ElementId, Name, Side, Technology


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


def test_a_relationship_to_an_undeclared_target_is_an_unknown_reference(model):
    with pytest.raises(UnknownElement) as caught:
        model.relate(eid("tui"), eid("ghost"), Description("Calls"))

    assert caught.value.element_id == eid("ghost")
    assert caught.value.referenced_by == eid("tui")
    assert model.relationships == ()


def test_a_relationship_from_an_undeclared_source_is_an_unknown_reference(model):
    with pytest.raises(UnknownElement) as caught:
        model.relate(eid("ghost"), eid("backend"), Description("Calls"))

    assert caught.value.element_id == eid("ghost")
    assert caught.value.referenced_by == eid("backend")
    assert model.relationships == ()


def test_an_element_cannot_relate_to_itself(model):
    with pytest.raises(SelfRelationship) as caught:
        model.relate(eid("backend"), eid("backend"), Description("Calls itself"))

    assert caught.value.element_id == eid("backend")
    assert model.relationships == ()


def test_the_same_arrow_is_drawn_once_whatever_its_technology(model):
    model.relate(eid("tui"), eid("backend"), Description("Calls"))

    with pytest.raises(DuplicateRelationship) as caught:
        model.relate(eid("tui"), eid("backend"), Description("Calls"), Technology("HTTP"))

    assert str(caught.value) == 'tui -> backend "Calls" is already drawn'
    assert len(model.relationships) == 1


def test_another_description_or_direction_is_another_arrow(model):
    model.relate(eid("tui"), eid("backend"), Description("Calls"))
    model.relate(eid("tui"), eid("backend"), Description("Listens to"))
    model.relate(eid("backend"), eid("tui"), Description("Calls"))

    assert len(model.relationships) == 3

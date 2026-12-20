import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import DuplicateElement, UnknownElement
from vellum.domain.model.entities import Container, Person, SoftwareSystem
from vellum.domain.model.values import (
    Color,
    ContainerShape,
    Description,
    ElementId,
    Name,
    Technology,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


def test_adding_two_persons_with_the_same_id_is_a_duplicate():
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))

    with pytest.raises(DuplicateElement) as caught:
        model.add_person(eid("reader"), Name("Another reader"))

    assert caught.value.element_id == eid("reader")
    assert [p.name for p in model.persons] == [Name("Reader")]


def test_a_software_system_is_added_with_its_name_description_and_color():
    model = C4Model()

    model.add_system(
        eid("mangahub"),
        Name("MangaHub"),
        Description("Tracks manga."),
        Color("#2f62b8"),
    )

    assert model.systems == (
        SoftwareSystem(
            eid("mangahub"), Name("MangaHub"), Description("Tracks manga."), Color("#2f62b8")
        ),
    )


def test_a_system_cannot_reuse_a_person_id():
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))

    with pytest.raises(DuplicateElement) as caught:
        model.add_system(eid("reader"), Name("Reader system"))

    assert caught.value.element_id == eid("reader")
    assert model.systems == ()


@pytest.mark.parametrize("shape", list(ContainerShape))
def test_a_container_of_each_shape_is_added_to_its_system(shape):
    model = C4Model()
    model.add_system(eid("mangahub"), Name("MangaHub"))

    model.add_container(
        eid("backend"),
        Name("Backend"),
        system=eid("mangahub"),
        technology=Technology("Go, Gin"),
        description=Description("Serves the REST API."),
        shape=shape,
    )

    assert model.containers == (
        Container(
            eid("backend"),
            Name("Backend"),
            system=eid("mangahub"),
            technology=Technology("Go, Gin"),
            description=Description("Serves the REST API."),
            shape=shape,
        ),
    )


def test_a_container_without_a_shape_is_a_box():
    model = C4Model()

    container = model.add_container(eid("api"), Name("API"))

    assert container.shape is ContainerShape.BOX
    assert container.system is None


def test_a_container_in_an_undeclared_system_is_an_unknown_reference():
    model = C4Model()

    with pytest.raises(UnknownElement) as caught:
        model.add_container(eid("backend"), Name("Backend"), system=eid("mangahub"))

    assert caught.value.element_id == eid("mangahub")
    assert caught.value.referenced_by == eid("backend")
    assert model.containers == ()


def test_a_container_cannot_belong_to_a_person_as_if_it_were_a_system():
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))

    with pytest.raises(UnknownElement) as caught:
        model.add_container(eid("backend"), Name("Backend"), system=eid("reader"))

    assert caught.value.element_id == eid("reader")
    assert caught.value.referenced_by == eid("backend")


def test_a_container_cannot_be_declared_in_a_second_system():
    model = C4Model()
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_system(eid("billing"), Name("Billing"))
    model.add_container(eid("redis"), Name("Redis"), system=eid("mangahub"))

    with pytest.raises(DuplicateElement) as caught:
        model.add_container(eid("redis"), Name("Redis"), system=eid("billing"))

    assert caught.value.element_id == eid("redis")
    assert [c.system for c in model.containers] == [eid("mangahub")]


def test_any_declared_element_is_found_by_id():
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("tui"), Name("TUI client"), system=eid("mangahub"))

    assert model.element(eid("reader")) == Person(eid("reader"), Name("Reader"))
    assert model.element(eid("mangahub")) == SoftwareSystem(eid("mangahub"), Name("MangaHub"))
    assert model.element(eid("tui")) == Container(
        eid("tui"), Name("TUI client"), system=eid("mangahub")
    )


def test_looking_up_an_undeclared_element_is_an_unknown_element():
    model = C4Model()

    with pytest.raises(UnknownElement) as caught:
        model.element(eid("ghost"))

    assert caught.value.element_id == eid("ghost")


def test_persons_are_added_in_declaration_order_with_description_and_color():
    model = C4Model()

    model.add_person(eid("reader"), Name("Reader"), Description("Tracks manga and chats."))
    model.add_person(eid("admin"), Name("Admin"), color=Color("#3b7a1e"))

    assert model.persons == (
        Person(eid("reader"), Name("Reader"), Description("Tracks manga and chats.")),
        Person(eid("admin"), Name("Admin"), color=Color("#3b7a1e")),
    )


def test_a_container_cannot_reuse_a_system_id():
    model = C4Model()
    model.add_system(eid("mangahub"), Name("MangaHub"))

    with pytest.raises(DuplicateElement) as caught:
        model.add_container(eid("mangahub"), Name("MangaHub"), system=eid("mangahub"))

    assert caught.value.element_id == eid("mangahub")
    assert model.containers == ()

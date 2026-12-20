import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.errors import DuplicateElement
from vd.domain.model.entities import Container, SoftwareSystem
from vd.domain.model.values import (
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

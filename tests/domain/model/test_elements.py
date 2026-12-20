import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.errors import DuplicateElement
from vd.domain.model.entities import SoftwareSystem
from vd.domain.model.values import Color, Description, ElementId, Name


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

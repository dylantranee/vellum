import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.errors import DuplicateElement
from vd.domain.model.values import ElementId, Name


def eid(value: str) -> ElementId:
    return ElementId(value)


def test_adding_two_persons_with_the_same_id_is_a_duplicate():
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))

    with pytest.raises(DuplicateElement) as caught:
        model.add_person(eid("reader"), Name("Another reader"))

    assert caught.value.element_id == eid("reader")
    assert [p.name for p in model.persons] == [Name("Reader")]

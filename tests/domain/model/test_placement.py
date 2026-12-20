import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.values import (
    Aligned,
    Alignment,
    Direction,
    Directional,
    ElementId,
    Length,
    Name,
    Placement,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    for id in ("reader", "tui", "backend", "redis"):
        model.add_person(eid(id), Name(id))
    return model


def test_an_unplaced_element_has_an_empty_placement(model):
    assert model.placement_of(eid("reader")) == Placement()


def test_one_directional_constraint_sets_only_its_axis(model):
    right_of_reader = Directional(Direction.RIGHT_OF, eid("reader"), Length(140))

    model.place(eid("tui"), right_of_reader)

    assert model.placement_of(eid("tui")) == Placement(x=right_of_reader)


def test_an_element_can_be_placed_on_both_axes(model):
    right_of_tui = Directional(Direction.RIGHT_OF, eid("tui"), Length(190))
    below_tui = Directional(Direction.BELOW, eid("tui"), Length(80))
    align_top_tui = Aligned(Alignment.TOP, eid("tui"))

    model.place(eid("backend"), right_of_tui)
    model.place(eid("backend"), below_tui)
    model.place(eid("redis"), align_top_tui)

    assert model.placement_of(eid("backend")) == Placement(x=right_of_tui, y=below_tui)
    assert model.placement_of(eid("redis")) == Placement(y=align_top_tui)

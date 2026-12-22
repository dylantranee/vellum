import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import (
    ConflictingPlacement,
    PlacementCycle,
    SelfPlacement,
    SystemReference,
    UnknownElement,
)
from vellum.domain.model.values import (
    Absolute,
    Axis,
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


def test_two_constraints_on_the_x_axis_conflict(model):
    right_of_reader = Directional(Direction.RIGHT_OF, eid("reader"), Length(140))
    model.place(eid("tui"), right_of_reader)

    with pytest.raises(ConflictingPlacement) as caught:
        model.place(eid("tui"), Aligned(Alignment.LEFT, eid("backend")))

    assert caught.value.element_id == eid("tui")
    assert caught.value.axis is Axis.X
    assert model.placement_of(eid("tui")) == Placement(x=right_of_reader)


def test_two_constraints_on_the_y_axis_conflict(model):
    below_reader = Directional(Direction.BELOW, eid("reader"), Length(320))
    model.place(eid("tui"), below_reader)

    with pytest.raises(ConflictingPlacement) as caught:
        model.place(eid("tui"), Absolute(Axis.Y, Length(40)))

    assert caught.value.axis is Axis.Y
    assert model.placement_of(eid("tui")) == Placement(y=below_reader)


def test_placing_an_undeclared_element_is_an_unknown_element(model):
    with pytest.raises(UnknownElement) as caught:
        model.place(eid("ghost"), Directional(Direction.BELOW, eid("reader"), Length(80)))

    assert caught.value.element_id == eid("ghost")


def test_placing_relative_to_an_undeclared_target_is_an_unknown_reference(model):
    with pytest.raises(UnknownElement) as caught:
        model.place(eid("tui"), Aligned(Alignment.TOP, eid("ghost")))

    assert caught.value.element_id == eid("ghost")
    assert caught.value.referenced_by == eid("tui")
    assert model.placement_of(eid("tui")) == Placement()


def test_placing_an_element_relative_to_itself_is_refused(model):
    with pytest.raises(SelfPlacement) as caught:
        model.place(eid("tui"), Directional(Direction.RIGHT_OF, eid("tui"), Length(10)))

    assert caught.value.element_id == eid("tui")
    assert model.placement_of(eid("tui")) == Placement()


def test_two_elements_placed_relative_to_each_other_form_a_cycle(model):
    model.place(eid("reader"), Directional(Direction.BELOW, eid("tui"), Length(80)))

    with pytest.raises(PlacementCycle) as caught:
        model.place(eid("tui"), Directional(Direction.RIGHT_OF, eid("reader"), Length(140)))

    assert caught.value.path == (eid("tui"), eid("reader"), eid("tui"))
    assert model.placement_of(eid("tui")) == Placement()


def test_a_longer_cycle_reports_every_element_on_its_path(model):
    model.place(eid("tui"), Directional(Direction.RIGHT_OF, eid("reader"), Length(140)))
    model.place(eid("backend"), Directional(Direction.RIGHT_OF, eid("tui"), Length(190)))

    with pytest.raises(PlacementCycle) as caught:
        model.place(eid("reader"), Aligned(Alignment.TOP, eid("backend")))

    assert caught.value.path == (eid("reader"), eid("backend"), eid("tui"), eid("reader"))
    assert "reader, backend, tui, reader" in str(caught.value)


def test_a_system_is_not_placed_in_a_model_without_views(model):
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("web"), Name("Web"), system=eid("mangahub"))

    with pytest.raises(SystemReference) as caught:
        model.place(eid("mangahub"), Absolute(Axis.X, Length(5)))

    assert str(caught.value) == "place a container of 'mangahub', not the system"
    assert model.placement_of(eid("mangahub")) == Placement()

import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import (
    ConflictingPlacement,
    ContainedRelationship,
    PlacementCycle,
    SelfPlacement,
    SystemReference,
    UnknownElement,
    UnknownView,
)
from vellum.domain.model.values import (
    Aligned,
    Alignment,
    Description,
    Direction,
    Directional,
    ElementId,
    Length,
    Name,
    Placement,
    ViewId,
    ViewKind,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


def right_of(target: str) -> Directional:
    return Directional(Direction.RIGHT_OF, eid(target), Length(100))


CONTEXT = ViewId(ViewKind.CONTEXT, eid("mangahub"))
CONTAINERS = ViewId(ViewKind.CONTAINERS, eid("mangahub"))
COMPONENTS = ViewId(ViewKind.COMPONENTS, eid("backend"))
LANDSCAPE = ViewId(ViewKind.LANDSCAPE)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("tui"), Name("TUI client"), system=eid("mangahub"))
    model.add_container(eid("backend"), Name("Backend"), system=eid("mangahub"))
    model.add_component(eid("library"), Name("library"), container=eid("backend"))
    model.add_system(eid("anilist"), Name("AniList API"))
    return model


def placements(projection):
    return {b.element.id.value: b.placement for b in projection.boxes if b.placement.axes}


def test_views_are_listed_from_the_widest_to_the_closest(model):
    assert [view.id for view in model.views] == [CONTEXT, CONTAINERS, COMPONENTS]

    model.add_group(Name("Readers"))
    model.add_person(eid("guest"), Name("Guest"), group=Name("Readers"))

    assert [view.id for view in model.views] == [LANDSCAPE, CONTEXT, CONTAINERS, COMPONENTS]


def test_each_drawing_has_the_placements_of_its_own_braces(model):
    model.relate(eid("reader"), eid("tui"), Description("Uses"))
    model.relate(eid("tui"), eid("library"), Description("Reads"))

    assert model.place_inside(eid("mangahub"), eid("tui"), right_of("reader")) == CONTAINERS
    assert model.place_inside(eid("backend"), eid("library"), right_of("tui")) == COMPONENTS

    assert placements(model.project(CONTAINERS)) == {"tui": Placement(x=right_of("reader"))}
    assert placements(model.project(COMPONENTS)) == {"library": Placement(x=right_of("tui"))}
    assert placements(model.project(CONTEXT)) == {}
    assert model.placement_of(eid("tui")) == Placement()


def test_placement_rules_hold_within_the_braces_and_name_the_drawing(model):
    model.place_inside(eid("mangahub"), eid("tui"), right_of("reader"))

    for element, placement, expected in [
        ("reader", right_of("tui"), PlacementCycle),
        ("tui", Aligned(Alignment.LEFT, eid("reader")), ConflictingPlacement),
        ("tui", right_of("tui"), SelfPlacement),
        ("tui", right_of("ghost"), UnknownElement),
        ("ghost", right_of("tui"), UnknownElement),
    ]:
        with pytest.raises(expected) as caught:
            model.place_inside(eid("mangahub"), eid(element), placement)
        assert caught.value.view == CONTAINERS


@pytest.mark.parametrize(
    "scope, boundary, message",
    [
        ("mangahub", "mangahub", "place against a container of 'mangahub', not the system"),
        ("backend", "backend", "place against a component of 'backend', not the container"),
        ("backend", "mangahub", "place against a container of 'mangahub', not the system"),
    ],
)
def test_nothing_is_placed_against_a_boundary_of_the_drawing(model, scope, boundary, message):
    with pytest.raises(SystemReference) as caught:
        model.place_inside(eid(scope), eid("reader"), right_of(boundary))

    assert caught.value.element_id == eid(boundary)
    assert str(caught.value) == message


def test_a_boundary_of_the_drawing_is_not_placed_itself(model):
    with pytest.raises(SystemReference) as caught:
        model.place_inside(eid("mangahub"), eid("mangahub"), right_of("reader"))

    assert str(caught.value) == "place a container of 'mangahub', not the system"


def test_a_system_drawn_as_a_box_can_be_placed_against(model):
    model.place(eid("mangahub"), right_of("reader"))
    model.place(eid("anilist"), right_of("mangahub"))
    model.place_inside(eid("mangahub"), eid("anilist"), right_of("tui"))

    assert model.placement_of(eid("anilist")) == Placement(x=right_of("mangahub"))


def test_the_braces_of_a_group_are_for_the_landscape(model):
    assert model.place_inside(None, eid("anilist"), right_of("reader")) == LANDSCAPE


def test_an_arrow_may_start_or_end_at_a_system(model):
    model.relate(eid("mangahub"), eid("anilist"), Description("Seeds from"))
    model.relate(eid("library"), eid("anilist"), Description("Reads"))

    assert len(model.relationships) == 2


@pytest.mark.parametrize("ends", [("tui", "mangahub"), ("mangahub", "library"), ("library", "backend")])
def test_no_arrow_joins_an_element_and_one_that_contains_it(model, ends):
    with pytest.raises(ContainedRelationship):
        model.relate(eid(ends[0]), eid(ends[1]), Description("Uses"))


@pytest.mark.parametrize("view", [LANDSCAPE, ViewId(ViewKind.CONTEXT, eid("anilist"))])
def test_a_view_the_model_does_not_make_is_unknown(model, view):
    with pytest.raises(UnknownView):
        model.project(view)


def test_a_view_keeps_its_id(model):
    with pytest.raises(AttributeError):
        model.view(CONTAINERS).id = COMPONENTS

    assert model.view(CONTAINERS).id == CONTAINERS

import pytest

from vellum.domain.model.c4model import MAX_VIEWS, C4Model
from vellum.domain.model.errors import (
    AlreadyHidden,
    ConflictingPlacement,
    ConflictingSides,
    ContainedRelationship,
    DuplicateView,
    HiddenScope,
    MissingSides,
    OutsideView,
    PlacementCycle,
    SelfPlacement,
    SelfRelationship,
    SystemReference,
    TooManyViews,
    UnknownElement,
    UnknownView,
    UnknownViewKind,
    WrongScope,
)
from vellum.domain.model.values import (
    Aligned,
    Alignment,
    ArrowSides,
    Description,
    Direction,
    Directional,
    ElementId,
    ElementKind,
    Length,
    Name,
    Placement,
    Side,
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


@pytest.fixture
def drawn(model) -> C4Model:
    for view in (LANDSCAPE, CONTEXT, CONTAINERS, COMPONENTS):
        model.add_view(view.kind.value, view.scope)
    return model


def test_views_are_listed_in_order_and_replace_the_implicit_one(drawn):
    assert [view.id for view in drawn.views] == [LANDSCAPE, CONTEXT, CONTAINERS, COMPONENTS]


def test_a_view_kind_that_does_not_exist_is_unknown(model):
    with pytest.raises(UnknownViewKind) as caught:
        model.add_view("container", eid("backend"))

    assert caught.value.kind == "container"
    assert str(caught.value) == (
        "unknown view 'container'; expected landscape, context, containers or components"
    )


@pytest.mark.parametrize(
    "kind, scope, actual, message",
    [
        ("landscape", "mangahub", ElementKind.SYSTEM, "a landscape view takes no scope"),
        ("context", None, None, "expected a system after 'view context'"),
        ("components", None, None, "expected a container after 'view components'"),
        ("context", "reader", ElementKind.PERSON, "'reader' is a person; a context view takes a system"),
        ("containers", "backend", ElementKind.CONTAINER, "'backend' is a container; a containers view takes a system"),
        ("components", "mangahub", ElementKind.SYSTEM, "'mangahub' is a system; a components view takes a container"),
    ],
)
def test_a_view_takes_a_scope_of_its_own_kind(model, kind, scope, actual, message):
    with pytest.raises(WrongScope) as caught:
        model.add_view(kind, eid(scope) if scope else None)

    assert (caught.value.kind, caught.value.actual) == (ViewKind(kind), actual)
    assert caught.value.scope == (eid(scope) if scope else None)
    assert str(caught.value) == message


def test_the_scope_of_a_view_is_declared(model):
    with pytest.raises(UnknownElement) as caught:
        model.add_view("context", eid("ghost"))

    assert caught.value.element_id == eid("ghost")


def test_the_same_kind_and_scope_twice_is_a_duplicate(drawn):
    drawn.add_view("context", eid("anilist"))

    with pytest.raises(DuplicateView) as caught:
        drawn.add_view("context", eid("mangahub"))

    assert caught.value.view == CONTEXT


def test_a_model_has_at_most_50_views():
    model = C4Model()
    for i in range(51):
        model.add_system(eid(f"s{i}"), Name("S"))
    for i in range(50):
        model.add_view("context", eid(f"s{i}"))

    with pytest.raises(TooManyViews) as caught:
        model.add_view("context", eid("s50"))

    assert caught.value.limit == MAX_VIEWS == 50


def test_each_view_has_its_own_placements(drawn):
    drawn.place(eid("tui"), right_of("reader"), CONTAINERS)
    drawn.place(eid("reader"), right_of("tui"), COMPONENTS)

    assert drawn.placement_of(eid("tui"), CONTAINERS) == Placement(x=right_of("reader"))
    assert drawn.placement_of(eid("tui"), COMPONENTS) == Placement()
    assert dict(drawn.view(COMPONENTS).placements) == {eid("reader"): Placement(x=right_of("tui"))}


def test_placement_rules_hold_within_a_view_and_name_it(drawn):
    drawn.place(eid("tui"), right_of("reader"), CONTAINERS)

    for element, placement, expected in [
        ("reader", right_of("tui"), PlacementCycle),
        ("tui", Aligned(Alignment.LEFT, eid("reader")), ConflictingPlacement),
        ("tui", right_of("tui"), SelfPlacement),
        ("tui", right_of("ghost"), UnknownElement),
        ("ghost", right_of("tui"), UnknownElement),
    ]:
        with pytest.raises(expected) as caught:
            drawn.place(eid(element), placement, CONTAINERS)
        assert caught.value.view == CONTAINERS


@pytest.mark.parametrize(
    "view, boundary, message",
    [
        (CONTAINERS, "mangahub", "place against a container of 'mangahub', not the system"),
        (COMPONENTS, "backend", "place against a component of 'backend', not the container"),
        (COMPONENTS, "mangahub", "place against a container of 'mangahub', not the system"),
    ],
)
def test_nothing_is_placed_against_a_boundary_of_the_view(drawn, view, boundary, message):
    with pytest.raises(SystemReference) as caught:
        drawn.place(eid("reader"), right_of(boundary), view)

    assert caught.value.element_id == eid(boundary)
    assert str(caught.value) == message


def test_a_boundary_of_the_view_is_not_placed_itself(drawn):
    with pytest.raises(SystemReference) as caught:
        drawn.place(eid("mangahub"), right_of("reader"), CONTAINERS)

    assert str(caught.value) == "place a container of 'mangahub', not the system"


def test_a_system_drawn_as_a_box_can_be_placed_against(drawn):
    drawn.place(eid("mangahub"), right_of("reader"), CONTEXT)
    drawn.place(eid("anilist"), right_of("mangahub"), CONTEXT)
    drawn.place(eid("anilist"), right_of("tui"), CONTAINERS)

    assert drawn.placement_of(eid("anilist"), CONTEXT) == Placement(x=right_of("mangahub"))


def test_hiding_is_per_view(drawn):
    drawn.hide(eid("reader"), CONTEXT)

    assert drawn.view(CONTEXT).hidden == {eid("reader")}
    assert drawn.view(CONTAINERS).hidden == frozenset()


def test_what_cannot_be_hidden(drawn):
    drawn.hide(eid("reader"), CONTAINERS)

    for element, view, expected in [
        ("reader", CONTAINERS, AlreadyHidden),
        ("mangahub", CONTAINERS, HiddenScope),
        ("mangahub", CONTEXT, HiddenScope),
        ("mangahub", COMPONENTS, SystemReference),
        ("ghost", CONTAINERS, UnknownElement),
    ]:
        with pytest.raises(expected) as caught:
            drawn.hide(eid(element), view)
        assert caught.value.element_id == eid(element)
        assert caught.value.view == view


def test_sides_are_kept_per_view_and_direction(drawn):
    sides = ArrowSides(Side.RIGHT, None)
    back = ArrowSides(None, Side.LEFT)

    drawn.route_sides(eid("reader"), eid("tui"), sides, CONTAINERS)
    drawn.route_sides(eid("tui"), eid("reader"), back, CONTAINERS)

    assert dict(drawn.view(CONTAINERS).sides) == {
        (eid("reader"), eid("tui")): sides,
        (eid("tui"), eid("reader")): back,
    }
    assert dict(drawn.view(CONTEXT).sides) == {}


def test_what_a_side_line_cannot_say(drawn):
    left = ArrowSides(from_side=Side.LEFT)
    drawn.route_sides(eid("reader"), eid("tui"), left, CONTAINERS)

    for source, target, sides, view, expected in [
        ("reader", "tui", left, CONTAINERS, ConflictingSides),
        ("tui", "reader", ArrowSides(), CONTAINERS, MissingSides),
        ("tui", "tui", left, CONTAINERS, SelfRelationship),
        ("tui", "ghost", left, CONTAINERS, UnknownElement),
        ("ghost", "tui", left, CONTAINERS, UnknownElement),
        ("reader", "mangahub", left, CONTAINERS, SystemReference),
        ("backend", "library", left, LANDSCAPE, ContainedRelationship),
    ]:
        with pytest.raises(expected) as caught:
            drawn.route_sides(eid(source), eid(target), sides, view)
        assert caught.value.view == view


def test_with_views_an_arrow_may_start_or_end_at_a_system(drawn):
    drawn.relate(eid("mangahub"), eid("anilist"), Description("Seeds from"))
    drawn.relate(eid("library"), eid("anilist"), Description("Reads"))

    assert len(drawn.relationships) == 2


@pytest.mark.parametrize("ends", [("tui", "mangahub"), ("mangahub", "library"), ("library", "backend")])
def test_with_views_no_arrow_joins_an_element_and_one_that_contains_it(drawn, ends):
    with pytest.raises(ContainedRelationship):
        drawn.relate(eid(ends[0]), eid(ends[1]), Description("Uses"))


def test_with_views_placement_and_sides_go_inside_them(drawn):
    with pytest.raises(OutsideView):
        drawn.place(eid("tui"), right_of("reader"))
    with pytest.raises(OutsideView):
        drawn.relate(eid("reader"), eid("tui"), Description("Uses"), to_side=Side.LEFT)


def test_a_model_already_placed_takes_no_views(model):
    model.place(eid("tui"), right_of("reader"))

    with pytest.raises(OutsideView) as caught:
        model.use_views()

    assert caught.value.element_ids == (eid("tui"),)


def test_a_model_with_a_sided_arrow_takes_no_views(model):
    model.relate(eid("reader"), eid("tui"), Description("Uses"), to_side=Side.LEFT)

    with pytest.raises(OutsideView) as caught:
        model.use_views()

    assert caught.value.element_ids == (eid("reader"), eid("tui"))


def test_a_model_that_uses_views_follows_their_rules_before_the_first_is_added(model):
    model.use_views()

    model.relate(eid("reader"), eid("mangahub"), Description("Uses"))

    assert model.views == ()


def test_a_view_that_was_not_added_is_unknown(model):
    with pytest.raises(UnknownView):
        model.hide(eid("reader"), CONTEXT)


def test_a_view_keeps_the_id_it_was_added_with(drawn):
    with pytest.raises(AttributeError):
        drawn.view(CONTAINERS).id = COMPONENTS

    assert drawn.view(CONTAINERS).id == CONTAINERS

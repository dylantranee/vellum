import pytest

from vellum.domain.model.c4model import MAX_VIEWS, C4Model
from vellum.domain.model.errors import UnknownView
from vellum.domain.model.projection import ShownArrow
from vellum.domain.model.values import (
    Color,
    Description,
    Direction,
    Directional,
    ElementId,
    Length,
    Name,
    Placement,
    Side,
    Technology,
    ViewId,
    ViewKind,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("tui"), Name("TUI client"), system=eid("mangahub"))
    model.add_container(eid("proxy"), Name("Proxy"))
    model.add_system(eid("anilist"), Name("AniList API"))
    model.add_person(eid("reader"), Name("Reader"))
    return model


CONTEXT = ViewId(ViewKind.CONTEXT, eid("mangahub"))
CONTAINERS = ViewId(ViewKind.CONTAINERS, eid("mangahub"))


def ids(projection):
    return [box.element.id.value for box in projection.boxes]


def test_a_model_with_nothing_to_look_inside_has_one_drawing_with_no_id():
    model = C4Model()
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("proxy"), Name("Proxy"))

    [view] = model.views

    assert view.id is None


def test_a_model_makes_a_view_for_each_thing_it_can_look_inside(model):
    model.add_container(eid("scraper"), Name("Scraper"), system=eid("anilist"))
    model.add_component(eid("search"), Name("Search"), container=eid("tui"))

    assert [str(view.id) for view in model.views] == [
        "context mangahub", "containers mangahub", "containers anilist", "components tui",
    ]


def test_with_components_but_no_system_the_first_view_is_a_landscape():
    model = C4Model()
    model.add_container(eid("api"), Name("API"))
    model.add_component(eid("orders"), Name("Orders"), container=eid("api"))

    assert [str(view.id) for view in model.views] == ["landscape", "components api"]


def test_the_centre_is_the_first_system_with_containers():
    model = C4Model()
    model.add_system(eid("bank"), Name("Bank"))
    model.add_system(eid("shop"), Name("Shop"))
    model.add_container(eid("web"), Name("Web"), system=eid("shop"))

    assert model.project(model.views[0].id).centre == eid("shop")


def views(model):
    return [(str(view.id), view.whole) for view in model.views]


def test_a_written_view_replaces_only_the_made_one_of_the_same_drawing(model):
    model.add_view("containers", eid("mangahub"))
    assert views(model) == [("context mangahub", True), ("containers mangahub", False)]

    model.add_view("landscape")
    assert [id for id, _ in views(model)] == ["landscape", "context mangahub", "containers mangahub"]


def test_any_written_context_replaces_the_made_one(model):
    model.add_view("context", eid("anilist"))

    assert views(model) == [("context anilist", False), ("containers mangahub", False)]


def test_views_run_from_the_widest_to_the_closest_in_the_order_of_their_elements(model):
    model.add_view("containers", eid("mangahub"))
    model.add_view("context", eid("anilist"))
    model.add_view("context", eid("mangahub"))
    model.add_view("landscape")

    assert [id for id, _ in views(model)] == [
        "landscape", "context mangahub", "context anilist", "containers mangahub",
    ]


def test_a_context_is_made_beside_a_landscape_when_nothing_has_an_inside():
    model = C4Model()
    model.add_system(eid("shop"), Name("Shop"))
    model.add_view("landscape")

    assert views(model) == [("landscape", False), ("context shop", False)]


def test_written_views_come_before_made_ones_within_the_limit():
    model = C4Model()
    for n in range(MAX_VIEWS + 5):
        model.add_system(eid(f"s{n}"), Name("S"))
        model.add_container(eid(f"c{n}"), Name("C"), system=eid(f"s{n}"))
    last = eid(f"s{MAX_VIEWS + 4}")
    model.add_view("containers", last)

    assert len(model.views) == MAX_VIEWS
    assert ViewId(ViewKind.CONTAINERS, last) in [view.id for view in model.views]


def test_a_made_view_cannot_be_changed(model):
    with pytest.raises(UnknownView):
        model.hide(eid("anilist"), CONTEXT)


def test_no_more_views_are_made_than_a_file_may_have():
    model = C4Model()
    for n in range(MAX_VIEWS + 5):
        model.add_system(eid(f"s{n}"), Name("S"))
        model.add_container(eid(f"c{n}"), Name("C"), system=eid(f"s{n}"))

    assert len(model.views) == MAX_VIEWS


def test_the_made_context_shows_what_nothing_joins_too_and_a_written_one_does_not(model):
    assert ids(model.project(CONTEXT)) == ["reader", "mangahub", "anilist", "proxy"]

    model.add_view("context", eid("mangahub"))

    assert ids(model.project(CONTEXT)) == ["mangahub"]


def test_an_arrow_keeps_its_sides_only_where_both_its_ends_are_drawn(model):
    model.relate(eid("reader"), eid("tui"), Description("Uses"), from_side=Side.RIGHT)
    model.relate(eid("tui"), eid("proxy"), Description("Calls"), Technology("HTTP"))

    assert model.project(CONTAINERS).arrows == (
        ShownArrow(0, eid("reader"), eid("tui"), Description("Uses"), None, Side.RIGHT, None),
        ShownArrow(1, eid("tui"), eid("proxy"), Description("Calls"), Technology("HTTP"), None, None),
    )
    assert model.project(CONTEXT).arrows[0] == ShownArrow(
        0, eid("reader"), eid("mangahub"), Description("Uses")
    )


def right_of(id: str) -> Directional:
    return Directional(Direction.RIGHT_OF, eid(id), Length(140))


def below(id: str) -> Directional:
    return Directional(Direction.BELOW, eid(id), Length(140))


def placements(projection):
    return {b.element.id.value: b.placement for b in projection.boxes if b.placement.axes}


@pytest.fixture
def joined(model) -> C4Model:
    model.relate(eid("reader"), eid("tui"), Description("Uses"))
    model.relate(eid("tui"), eid("anilist"), Description("Reads"))
    return model


def test_a_declared_placement_holds_where_both_boxes_are_drawn(joined):
    joined.place(eid("tui"), right_of("reader"))
    joined.place(eid("mangahub"), right_of("reader"))
    joined.place(eid("anilist"), right_of("tui"))
    joined.place(eid("anilist"), below("reader"))

    assert placements(joined.project(CONTEXT)) == {
        "mangahub": Placement(x=right_of("reader")),
        "anilist": Placement(y=below("reader")),
    }
    assert placements(joined.project(CONTAINERS)) == {
        "tui": Placement(x=right_of("reader")),
        "anilist": Placement(right_of("tui"), below("reader")),
    }


def test_a_view_that_places_an_element_ignores_its_declared_placement(joined):
    joined.place(eid("tui"), right_of("reader"))
    joined.place(eid("anilist"), right_of("tui"))
    joined.add_view("containers", eid("mangahub"))
    joined.place(eid("anilist"), below("tui"), CONTAINERS)

    assert placements(joined.project(CONTAINERS)) == {
        "tui": Placement(x=right_of("reader")),
        "anilist": Placement(y=below("tui")),
    }


def test_a_declared_placement_that_would_close_a_cycle_in_a_view_is_left_out(joined):
    joined.place(eid("tui"), right_of("reader"))
    joined.add_view("containers", eid("mangahub"))
    joined.place(eid("reader"), below("tui"), CONTAINERS)

    assert placements(joined.project(CONTAINERS)) == {"reader": Placement(y=below("tui"))}


def test_a_placement_added_after_a_projection_is_in_the_next_one(joined):
    joined.project(CONTAINERS)
    joined.place(eid("tui"), right_of("reader"))

    assert placements(joined.project(CONTAINERS)) == {"tui": Placement(x=right_of("reader"))}


def test_a_shown_box_carries_its_color(model):
    model.define_theme("container", Color("#aa0000"))

    boxes = {box.element.id: box for box in model.project(CONTAINERS).boxes}

    assert boxes[eid("tui")].color == Color("#aa0000")
    assert boxes[eid("tui")].external is None


def test_an_arrow_is_undrawn_when_no_view_joins_even_what_holds_its_ends(joined):
    joined.relate(eid("reader"), eid("mangahub"), Description("Buys"))
    assert joined.undrawn_arrows() == ()

    joined.add_view("context", eid("anilist"))
    assert joined.undrawn_arrows() == (2,)

    joined.add_view("containers", eid("mangahub"))
    joined.hide(eid("anilist"), CONTAINERS)
    assert joined.undrawn_arrows() == (2,)

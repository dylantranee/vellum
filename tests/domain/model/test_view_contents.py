"""The model below is small enough to read every expected fact off it by hand."""

import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.values import (
    Color,
    Description,
    Direction,
    Directional,
    ElementId,
    Length,
    Name,
    Placement,
    Technology,
    ViewId,
    ViewKind,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


LANDSCAPE = ViewId(ViewKind.LANDSCAPE)
CONTEXT = ViewId(ViewKind.CONTEXT, eid("shop"))
CONTAINERS = ViewId(ViewKind.CONTAINERS, eid("shop"))
COMPONENTS = ViewId(ViewKind.COMPONENTS, eid("api"))


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_group(Name("Banks"))
    model.add_system(eid("bank"), Name("Bank"), group=Name("Banks"))
    model.add_system(eid("shop"), Name("Shop"))
    model.add_system(eid("post"), Name("Post"))
    model.add_person(eid("buyer"), Name("Buyer"))
    model.add_person(eid("clerk"), Name("Clerk"))
    model.add_container(eid("proxy"), Name("Proxy"))
    model.add_container(eid("web"), Name("Web"), system=eid("shop"))
    model.add_container(eid("api"), Name("API"), system=eid("shop"))
    model.add_container(eid("ledger"), Name("Ledger"), system=eid("bank"))
    model.add_component(eid("orders"), Name("Orders"), container=eid("api"))
    model.add_component(eid("stock"), Name("Stock"), container=eid("api"))
    return model


def relate(model: C4Model, *arrows: str) -> None:
    for arrow in arrows:
        source, target, *description = arrow.split()
        model.relate(eid(source), eid(target), Description(" ".join(description) or "uses"))


def show(model: C4Model, view: ViewId):
    return model.project(view)


def boxes(projection) -> list[str]:
    return [box.element.id.value for box in projection.boxes]


def arrows(projection) -> list[str]:
    return [f"{a.source} {a.target} {a.description}" for a in projection.arrows]


def test_a_context_view_shows_its_system_and_what_an_arrow_joins_to_it(model):
    relate(model, "buyer web", "orders ledger", "proxy api", "clerk bank")

    projection = show(model, CONTEXT)

    assert boxes(projection) == ["buyer", "shop", "bank", "proxy"]
    assert projection.boundaries == ()
    assert arrows(projection) == ["buyer shop uses", "shop bank uses", "proxy shop uses"]


def test_a_landscape_shows_every_person_system_and_container_in_no_system(model):
    relate(model, "buyer web", "web orders", "clerk ledger")

    projection = show(model, LANDSCAPE)

    assert sorted(boxes(projection)) == ["bank", "buyer", "clerk", "post", "proxy", "shop"]
    assert arrows(projection) == ["buyer shop uses", "clerk bank uses"]
    assert [box.external for box in projection.boxes] == [None] * 6


def test_a_containers_view_shows_the_containers_and_their_neighbours(model):
    relate(model, "buyer web", "web orders", "stock ledger", "clerk bank")

    projection = show(model, CONTAINERS)

    assert boxes(projection) == ["buyer", "web", "api", "bank"]
    [boundary] = projection.boundaries
    assert (boundary.element.id, boundary.members) == (eid("shop"), (eid("web"), eid("api")))
    assert arrows(projection) == ["buyer web uses", "web api uses", "api bank uses"]


def test_a_components_view_nests_the_container_in_its_system(model):
    relate(model, "web orders", "orders stock", "stock ledger", "buyer web")

    projection = show(model, COMPONENTS)

    assert boxes(projection) == ["web", "orders", "stock", "bank"]
    assert [(b.element.id.value, b.members, b.parent) for b in projection.boundaries] == [
        ("shop", (eid("web"),), None),
        ("api", (eid("orders"), eid("stock")), eid("shop")),
    ]
    assert arrows(projection) == ["web orders uses", "orders stock uses", "stock bank uses"]


def test_a_components_view_of_a_container_in_no_system_has_one_boundary(model):
    model.add_component(eid("cache"), Name("Cache"), container=eid("proxy"))
    relate(model, "cache web")

    projection = show(model, ViewId(ViewKind.COMPONENTS, eid("proxy")))

    assert [(b.element.id.value, b.parent) for b in projection.boundaries] == [("proxy", None)]
    assert boxes(projection) == ["cache", "shop"]


def test_an_arrow_to_a_boundary_of_the_view_is_not_drawn_and_shows_no_neighbour(model):
    relate(model, "buyer shop", "clerk api", "web orders")

    assert boxes(show(model, CONTAINERS)) == ["clerk", "web", "api"]
    assert arrows(model.project(CONTAINERS)) == ["clerk api uses", "web api uses"]
    assert boxes(show(model, COMPONENTS)) == ["web", "orders", "stock"]


def test_an_arrow_between_two_neighbours_is_drawn(model):
    relate(model, "buyer web", "clerk web", "buyer clerk Asks")

    assert "buyer clerk Asks" in arrows(show(model, CONTEXT))


def test_a_written_arrow_replaces_the_lifted_ones_of_its_pair_in_both_directions(model):
    relate(model, "web orders Orders", "stock web Reports", "web api Calls", "web api Polls")

    assert arrows(show(model, CONTAINERS)) == ["web api Calls", "web api Polls"]
    assert arrows(show(model, COMPONENTS)) == ["web orders Orders", "stock web Reports"]


def test_lifted_arrows_that_say_the_same_are_drawn_once(model):
    relate(model, "web orders", "web stock", "web stock Checks")
    model.add_component(eid("prices"), Name("Prices"), container=eid("api"))
    model.relate(eid("web"), eid("prices"), Description("uses"), Technology("HTTP"))
    relate(model, "orders web")

    projection = show(model, CONTAINERS)

    assert [(a.relationship, a.source.value) for a in projection.arrows] == [
        (0, "web"),
        (2, "web"),
        (3, "web"),
        (4, "api"),
    ]


def test_a_box_has_the_placement_of_its_own_view(model):
    relate(model, "buyer web")
    right_of_buyer = Directional(Direction.RIGHT_OF, eid("buyer"), Length(230))
    model.place_inside(eid("shop"), eid("web"), right_of_buyer)

    assert model.project(CONTAINERS).boxes[1].placement == Placement(x=right_of_buyer)
    assert {b.placement for b in model.project(CONTEXT).boxes} == {Placement()}


def test_external_systems_take_turns_in_declaration_order_whatever_view_shows_them(model):
    model.add_system(eid("mail"), Name("Mail"), color=Color("#123456"))
    model.add_system(eid("tax"), Name("Tax"))
    model.add_system(eid("idle"), Name("Idle"))
    model.define_theme("system", Color("#aa0000"))
    relate(model, "web tax", "web mail", "orders bank", "clerk idle")

    def externals(view):
        return {
            b.element.id.value: (b.external, b.color)
            for b in model.project(view).boxes
            if b.external is not None
        }

    everywhere = {"bank": (0, None), "mail": (1, Color("#123456")), "tax": (2, None)}
    assert externals(CONTEXT) == externals(CONTAINERS) == everywhere
    assert externals(COMPONENTS) == {"bank": (0, None)}
    assert externals(LANDSCAPE) == {}
    [shop] = [b for b in model.project(CONTEXT).boxes if b.element.id == eid("shop")]
    assert (shop.external, shop.color) == (None, Color("#aa0000"))


def test_an_arrow_or_a_system_added_after_a_projection_is_in_the_next_one(model):
    relate(model, "web bank")
    assert boxes(show(model, CONTAINERS)) == ["web", "api", "bank"]

    relate(model, "buyer web")
    assert boxes(model.project(CONTAINERS)) == ["buyer", "web", "api", "bank"]

    model.add_system(eid("tax"), Name("Tax"))
    relate(model, "web tax")
    before = [b.external for b in model.project(CONTAINERS).boxes if b.external is not None]
    relate(model, "ledger post")
    after = [b.external for b in model.project(CONTAINERS).boxes if b.external is not None]
    assert (before, after) == ([0, 1], [0, 2])


def test_a_view_leaves_out_a_placement_against_what_it_does_not_draw(model):
    model.place_inside(eid("shop"), eid("web"), Directional(Direction.RIGHT_OF, eid("buyer"), Length(10)))
    model.place_inside(eid("shop"), eid("web"), Directional(Direction.BELOW, eid("api"), Length(10)))

    [web] = [box for box in model.project(CONTAINERS).boxes if box.element.id == eid("web")]

    assert web.placement == Placement(y=Directional(Direction.BELOW, eid("api"), Length(10)))


def test_a_line_in_braces_names_only_what_its_view_draws(model):
    relate(model, "buyer web Uses", "web stock Checks")
    model.place_inside(eid("shop"), eid("web"), Directional(Direction.RIGHT_OF, eid("post"), Length(10)))
    model.place_inside(eid("shop"), eid("post"), Directional(Direction.BELOW, eid("buyer"), Length(10)))
    model.place_inside(eid("shop"), eid("orders"), Directional(Direction.BELOW, eid("web"), Length(10)))
    model.place_inside(eid("api"), eid("stock"), Directional(Direction.BELOW, eid("clerk"), Length(10)))

    mistakes = model.check_inside()

    assert [str(m) for m in mistakes] == [
        "'post' is not in the containers drawing of 'shop'; no arrow joins it to a container of 'shop'",
        "'orders' is not in the containers drawing of 'shop'",
        "'clerk' is not in the components drawing of 'api'; no arrow joins it to a component of 'api'",
    ]
    assert [m.view for m in mistakes] == [CONTAINERS, CONTAINERS, COMPONENTS]


def test_braces_that_draw_all_they_name_have_no_mistakes(model):
    relate(model, "buyer web Uses", "clerk web")
    model.place_inside(eid("shop"), eid("web"), Directional(Direction.RIGHT_OF, eid("buyer"), Length(10)))
    model.place_inside(eid("shop"), eid("clerk"), Directional(Direction.BELOW, eid("buyer"), Length(10)))

    assert model.check_inside() == ()


def test_a_system_in_the_group_of_the_one_in_view_is_external_too():
    model = C4Model()
    model.add_group(Name("Company"))
    model.add_system(eid("shop"), Name("Shop"), group=Name("Company"))
    model.add_system(eid("stock"), Name("Stock"), group=Name("Company"))
    relate(model, "shop stock")

    shown = {b.element.id.value: b.external for b in show(model, CONTEXT).boxes}
    assert shown == {"shop": None, "stock": 0}

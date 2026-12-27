import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.values import (
    Description,
    Direction,
    Directional,
    ElementId,
    Length,
    Name,
    ViewId,
    ViewKind,
)

READER, SHOP, WEB, PAY = (ElementId(id) for id in ("reader", "shop", "web", "pay"))


CONTEXT = ViewId(ViewKind.CONTEXT, SHOP)
CONTAINERS = ViewId(ViewKind.CONTAINERS, SHOP)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_system(PAY, Name("Payments"))
    model.add_system(SHOP, Name("Shop"))
    model.add_container(WEB, Name("Web"), system=SHOP)
    model.add_person(READER, Name("Reader"))
    return model


def test_a_system_with_containers_is_a_box_in_the_context_and_a_frame_in_its_own_view(model):
    assert [b.element.id for b in model.project(CONTEXT).boxes] == [READER, SHOP, PAY]
    assert model.project(CONTEXT).boundaries == ()
    assert [b.element.id for b in model.project(CONTAINERS).boundaries] == [SHOP]


def test_an_arrow_joins_a_system_with_containers_and_one_without(model):
    model.relate(READER, PAY, Description("Pays"))
    model.relate(READER, SHOP, Description("Uses"))

    arrows = model.project(CONTEXT).arrows
    assert [(a.source, a.target) for a in arrows] == [(READER, PAY), (READER, SHOP)]
    assert model.project(CONTAINERS).arrows == ()


def test_a_system_with_containers_is_placed_and_placed_against(model):
    beside_reader = Directional(Direction.RIGHT_OF, READER, Length(150))
    model.place(SHOP, beside_reader)
    model.place(PAY, Directional(Direction.BELOW, SHOP, Length(150)))

    assert model.placement_of(SHOP).x == beside_reader


def test_with_no_containers_the_first_system_is_the_centre():
    model = C4Model()
    model.add_system(SHOP, Name("Shop"))
    model.add_system(PAY, Name("Payments"))

    projection = model.project()

    assert projection.centre == SHOP
    assert [box.external for box in projection.boxes] == [None, 0]


def test_a_context_view_has_its_scope_as_the_centre(model):
    model.add_group(Name("Company"))
    model.add_person(ElementId("clerk"), Name("Clerk"), group=Name("Company"))

    assert model.project(CONTEXT).centre == SHOP
    assert model.project(ViewId(ViewKind.LANDSCAPE)).centre is None

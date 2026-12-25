import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import SystemReference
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


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_system(PAY, Name("Payments"))
    model.add_system(SHOP, Name("Shop"))
    model.add_container(WEB, Name("Web"), system=SHOP)
    model.add_person(READER, Name("Reader"))
    return model


def test_the_implicit_view_draws_only_a_system_with_a_container_as_a_boundary(model):
    projection = model.project()

    assert [box.element.id for box in projection.boxes] == [READER, WEB, PAY]
    assert [b.element.id for b in projection.boundaries] == [SHOP]


def test_an_arrow_joins_a_system_box_but_not_a_frame(model):
    model.relate(READER, PAY, Description("Pays"))

    [arrow] = model.project().arrows
    assert (arrow.source, arrow.target) == (READER, PAY)
    with pytest.raises(SystemReference):
        model.relate(READER, SHOP, Description("Uses"))


def test_a_system_box_is_placed_and_placed_against(model):
    beside_reader = Directional(Direction.RIGHT_OF, READER, Length(150))
    model.place(PAY, beside_reader)

    assert model.placement_of(PAY).x == beside_reader
    with pytest.raises(SystemReference):
        model.place(SHOP, Directional(Direction.BELOW, READER, Length(150)))


def test_a_frame_is_still_a_box_in_a_context_view(model):
    model.add_view("context", SHOP)

    projection = model.project(ViewId(ViewKind.CONTEXT, SHOP))
    assert [box.element.id for box in projection.boxes] == [SHOP]
    assert projection.boundaries == ()


def test_beside_a_frame_every_system_box_is_external(model):
    [_, _, pay] = model.project().boxes

    assert (model.project().centre, pay.external) == (None, 0)


def test_with_no_containers_the_first_system_is_the_centre():
    model = C4Model()
    model.add_system(SHOP, Name("Shop"))
    model.add_system(PAY, Name("Payments"))

    projection = model.project()

    assert projection.centre == SHOP
    assert [box.external for box in projection.boxes] == [None, 0]


def test_a_context_view_has_its_scope_as_the_centre(model):
    model.add_view("context", PAY)
    model.add_view("landscape")

    assert model.project(ViewId(ViewKind.CONTEXT, PAY)).centre == PAY
    assert model.project(ViewId(ViewKind.LANDSCAPE)).centre is None

import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import DuplicateGroup, UnknownGroup
from vellum.domain.model.projection import ShownGroup
from vellum.domain.model.values import (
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

LANDSCAPE = ViewId(ViewKind.LANDSCAPE)
BANK, SHOP = Name("Big Bank"), Name("Shop")


def eid(value: str) -> ElementId:
    return ElementId(value)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_group(BANK)
    model.add_group(SHOP)
    model.add_person(eid("buyer"), Name("Buyer"))
    model.add_system(eid("atm"), Name("ATM"), group=BANK)
    model.add_person(eid("clerk"), Name("Clerk"), group=BANK)
    model.add_container(eid("app"), Name("App"), system=eid("atm"))
    return model


def test_a_landscape_shows_each_group_with_the_boxes_in_it(model):
    # Shop is empty, so there is nothing to draw it around.
    assert model.project(LANDSCAPE).groups == (ShownGroup(BANK, (eid("clerk"), eid("atm"))),)


def test_a_placement_in_the_braces_of_a_group_holds_in_the_landscape_only(model):
    above_atm = Directional(Direction.ABOVE, eid("atm"), Length(100))

    assert model.place_inside(None, eid("buyer"), above_atm) == LANDSCAPE

    def placed(view):
        return {b.element.id.value: b.placement for b in model.project(view).boxes if b.placement.axes}

    model.relate(eid("buyer"), eid("atm"), Description("Uses"))
    assert placed(LANDSCAPE) == {"buyer": Placement(y=above_atm)}
    assert placed(ViewId(ViewKind.CONTEXT, eid("atm"))) == {}


@pytest.mark.parametrize("kind", [ViewKind.CONTEXT, ViewKind.CONTAINERS])
def test_no_other_view_shows_groups(model, kind):
    assert model.project(ViewId(kind, eid("atm"))).groups == ()


def test_only_a_group_with_members_makes_a_landscape():
    model = C4Model()
    model.add_group(BANK)
    model.add_person(eid("buyer"), Name("Buyer"))
    assert [view.id for view in model.views] == [None]

    model.add_person(eid("clerk"), Name("Clerk"), group=BANK)
    assert [view.id for view in model.views] == [LANDSCAPE]
    assert model.project(LANDSCAPE).groups == (ShownGroup(BANK, (eid("clerk"),)),)


def test_a_group_name_is_used_once(model):
    with pytest.raises(DuplicateGroup, match='group "Big Bank" is already declared'):
        model.add_group(BANK)


def test_a_member_needs_a_declared_group(model):
    with pytest.raises(UnknownGroup):
        model.add_system(eid("web"), Name("Web"), group=Name("Nope"))

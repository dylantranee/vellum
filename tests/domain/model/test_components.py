import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.entities import Component
from vellum.domain.model.errors import (
    ContainedRelationship,
    DuplicateElement,
    InvalidColor,
    NotInView,
    UnknownElement,
)
from vellum.domain.model.values import (
    Absolute,
    Axis,
    Color,
    Description,
    Direction,
    Directional,
    ElementId,
    ElementKind,
    Length,
    Name,
    Technology,
    Theme,
)


def eid(value: str) -> ElementId:
    return ElementId(value)


@pytest.fixture
def model() -> C4Model:
    model = C4Model()
    model.add_person(eid("reader"), Name("Reader"))
    model.add_system(eid("mangahub"), Name("MangaHub"))
    model.add_container(eid("backend"), Name("Backend"), system=eid("mangahub"))
    model.add_component(eid("library"), Name("library"), container=eid("backend"))
    return model


def test_a_component_keeps_what_it_was_declared_with(model):
    model.add_component(
        eid("auth"),
        Name("auth"),
        container=eid("backend"),
        technology=Technology("JWT"),
        description=Description("Signs tokens."),
        color=Color("#aa0000"),
    )

    auth = Component(
        eid("auth"), Name("auth"), eid("backend"), Technology("JWT"), Description("Signs tokens."), Color("#aa0000")
    )
    assert model.components[-1] == auth
    assert model.element(eid("auth")) == auth


def test_a_component_shares_the_ids_of_every_other_element(model):
    with pytest.raises(DuplicateElement):
        model.add_component(eid("reader"), Name("reader"), container=eid("backend"))
    with pytest.raises(DuplicateElement):
        model.add_person(eid("library"), Name("Library"))


@pytest.mark.parametrize("container", ["ghost", "mangahub"])
def test_a_component_belongs_to_a_declared_container(model, container):
    with pytest.raises(UnknownElement) as caught:
        model.add_component(eid("auth"), Name("auth"), container=eid(container))

    assert caught.value.element_id == eid(container)
    assert caught.value.referenced_by == eid("auth")


def test_a_component_color_must_be_a_hex_color(model):
    with pytest.raises(InvalidColor):
        model.add_component(eid("auth"), Name("auth"), container=eid("backend"), color=Color("red"))


def test_components_have_a_theme_of_their_own(model):
    model.define_theme("container", Color("#2f62b8"))
    assert model.color_of(eid("library")) is None

    theme = model.define_theme("component", Color("#7a3e9d"))

    assert theme == Theme(ElementKind.COMPONENT, Color("#7a3e9d"))
    assert model.color_of(eid("library")) == Color("#7a3e9d")


@pytest.mark.parametrize("ends", [("library", "backend"), ("backend", "library")])
def test_no_arrow_joins_a_component_and_the_container_that_contains_it(model, ends):
    source, target = map(eid, ends)

    with pytest.raises(ContainedRelationship) as caught:
        model.relate(source, target, Description("Uses"))

    assert (caught.value.outer, caught.value.inner) == (eid("backend"), eid("library"))
    assert model.relationships == ()


def test_a_component_is_not_placed_outside_a_view(model):
    beside_reader = Directional(Direction.RIGHT_OF, eid("reader"), Length(100))
    beside_library = Directional(Direction.RIGHT_OF, eid("library"), Length(100))

    for element, placement in [
        ("library", beside_reader),
        ("library", Absolute(Axis.X, Length(0))),
        ("reader", beside_library),
    ]:
        with pytest.raises(NotInView) as caught:
            model.place(eid(element), placement)
        assert caught.value.element_id == eid("library")
        assert caught.value.view is None


def test_a_file_with_components_and_no_view_is_not_drawn_without_them(model):
    with pytest.raises(NotImplementedError):
        model.project()

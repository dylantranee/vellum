"""``C4Model.project``: what a view shows. Every fact is stated here as ids, so
the tests say nothing about sizes or positions."""

import pytest

from vellum.domain.model.c4model import C4Model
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


def test_a_model_with_no_view_has_one_implicit_view(model):
    [view] = model.views

    assert view.id is None


def test_the_implicit_view_shows_people_and_containers_with_every_system_as_a_boundary(model):
    projection = model.project()

    assert [box.element.id for box in projection.boxes] == [eid("reader"), eid("tui"), eid("proxy")]
    assert [(b.element.id, b.members, b.parent) for b in projection.boundaries] == [
        (eid("mangahub"), (eid("tui"),), None),
        (eid("anilist"), (), None),
    ]


def test_the_implicit_view_draws_every_arrow_with_its_relationship_and_sides(model):
    model.relate(eid("reader"), eid("tui"), Description("Uses"), from_side=Side.RIGHT)
    model.relate(eid("tui"), eid("proxy"), Description("Calls"), Technology("HTTP"))

    assert model.project().arrows == (
        ShownArrow(0, eid("reader"), eid("tui"), Description("Uses"), None, Side.RIGHT, None),
        ShownArrow(1, eid("tui"), eid("proxy"), Description("Calls"), Technology("HTTP"), None, None),
    )


def test_a_shown_box_carries_its_placement_and_color(model):
    right_of_reader = Directional(Direction.RIGHT_OF, eid("reader"), Length(140))
    model.place(eid("tui"), right_of_reader)
    model.define_theme("container", Color("#aa0000"))

    boxes = {box.element.id: box for box in model.project().boxes}

    assert boxes[eid("tui")].placement == Placement(x=right_of_reader)
    assert boxes[eid("tui")].color == Color("#aa0000")
    assert boxes[eid("reader")].placement == Placement()
    assert boxes[eid("reader")].color is None
    assert boxes[eid("tui")].external is None

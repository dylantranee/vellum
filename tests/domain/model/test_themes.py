import pytest

from vd.domain.model.c4model import C4Model
from vd.domain.model.errors import UnknownTheme
from vd.domain.model.values import Color, ElementId, ElementKind, Name, Theme


def eid(value: str) -> ElementId:
    return ElementId(value)


def test_themes_are_defined_per_element_kind():
    model = C4Model()

    model.define_theme("person", Color("#3b7a1e"))
    model.define_theme("container", Color("#2f62b8"))
    model.define_theme("system", Color("#2f62b8"))

    assert model.themes == {
        ElementKind.PERSON: Theme(ElementKind.PERSON, Color("#3b7a1e")),
        ElementKind.CONTAINER: Theme(ElementKind.CONTAINER, Color("#2f62b8")),
        ElementKind.SYSTEM: Theme(ElementKind.SYSTEM, Color("#2f62b8")),
    }


def test_a_theme_for_a_kind_that_does_not_exist_is_unknown():
    model = C4Model()

    with pytest.raises(UnknownTheme) as caught:
        model.define_theme("database", Color("#2f62b8"))

    assert caught.value.kind == "database"
    assert model.themes == {}

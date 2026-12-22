import pytest

from vellum.domain.model.c4model import C4Model
from vellum.domain.model.errors import DuplicateTheme, InvalidColor, UnknownTheme
from vellum.domain.model.values import Color, ElementId, ElementKind, Name, Theme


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


@pytest.mark.parametrize("value", ["blue", "#12345", "#gggggg", "2f62b8"])
def test_a_theme_color_must_be_a_hex_color(value):
    model = C4Model()

    with pytest.raises(InvalidColor) as caught:
        model.define_theme("person", Color(value))

    assert caught.value.color == Color(value)
    assert model.themes == {}


def test_a_short_hex_theme_color_is_valid():
    model = C4Model()

    theme = model.define_theme("person", Color("#3b7"))

    assert theme == Theme(ElementKind.PERSON, Color("#3b7"))


def test_an_element_takes_the_theme_color_of_its_kind():
    model = C4Model()
    model.define_theme("person", Color("#3b7a1e"))
    model.define_theme("container", Color("#2f62b8"))
    model.add_person(eid("reader"), Name("Reader"))
    model.add_container(eid("tui"), Name("TUI client"))

    assert model.color_of(eid("reader")) == Color("#3b7a1e")
    assert model.color_of(eid("tui")) == Color("#2f62b8")


def test_an_inline_color_overrides_the_theme():
    model = C4Model()
    model.define_theme("system", Color("#2f62b8"))
    model.add_system(eid("mangahub"), Name("MangaHub"), color=Color("#aa0000"))

    assert model.color_of(eid("mangahub")) == Color("#aa0000")


def test_an_element_without_theme_or_inline_color_has_no_color():
    model = C4Model()
    model.define_theme("person", Color("#3b7a1e"))
    model.add_container(eid("tui"), Name("TUI client"))

    assert model.color_of(eid("tui")) is None


def test_a_kind_is_themed_once():
    model = C4Model()
    model.define_theme("person", Color("#111111"))

    with pytest.raises(DuplicateTheme) as caught:
        model.define_theme("person", Color("#222222"))

    assert caught.value.kind == ElementKind.PERSON
    assert str(caught.value) == "person is already themed"
    assert model.themes == {ElementKind.PERSON: Theme(ElementKind.PERSON, Color("#111111"))}

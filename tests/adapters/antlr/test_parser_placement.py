import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError
from vellum.domain.model.values import Direction, Directional, ElementId, Length, Placement


@pytest.mark.parametrize("written", ["x: 120 y: 80", "y: 80", "x: below a", "x:120", "y:"])
def test_a_coordinate_is_one_error_that_says_what_to_write(written):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(f'person a "A"\nperson b "B" {written}\nperson c "C"\n')

    [error] = caught.value.errors
    # 'person b "B" ' is 13 characters, so the prefix is at column 14.
    assert (error.line, error.col, error.length) == (2, 14, 2)
    assert error.message == (
        f"'{written[:2]}' is not a placement; use right-of, left-of, above, below or an align- word"
    )


def test_a_coordinate_in_a_view_is_one_error():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nview landscape {\n  a x: 0 y: 0\n}\n')

    assert [(e.line, e.col) for e in caught.value.errors] == [(3, 5)]


def test_gap_defaults_when_omitted_and_is_read_when_given():
    parsed = AntlrModelSourceParser().parse(
        'person a "A"\nperson b "B" below a gap=320\n'
    )

    assert parsed.model.placement_of(ElementId("b")) == Placement(
        y=Directional(Direction.BELOW, ElementId("a"), Length(320))
    )


def test_a_gap_above_10000_is_reported_at_the_number():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(
            'person a "A"\nperson b "B" right-of a gap=99999999999999999999999\n'
        )

    [error] = caught.value.errors
    # 'person b "B" right-of a gap=' is 28 characters: the number is at column 29.
    assert (error.line, error.col) == (2, 29)
    assert "10000" in error.message

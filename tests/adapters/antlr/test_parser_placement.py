import pytest

from vd.adapters.antlr.parser import AntlrModelSourceParser
from vd.application.dto import SourceError
from vd.domain.model.values import Direction, Directional, ElementId, Length, Placement


def test_axis_prefix_must_match_the_relation_axis():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nperson b "B" x: below a\n')

    [error] = caught.value.errors
    # 'person b "B" ' is 13 characters, so the prefix "x:" is at column 14.
    assert (error.line, error.col) == (2, 14)
    assert "below" in error.message
    assert "y" in error.message


def test_gap_defaults_when_omitted_and_is_read_when_given():
    parsed = AntlrModelSourceParser().parse(
        'person a "A"\nperson b "B" below a gap=320\n'
    )

    assert parsed.model.placement_of(ElementId("b")) == Placement(
        y=Directional(Direction.BELOW, ElementId("a"), Length(320))
    )


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_a_gap_above_10000_is_reported_at_the_number():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(
            'person a "A"\nperson b "B" right-of a gap=99999999999999999999999\n'
        )

    [error] = caught.value.errors
    # 'person b "B" right-of a gap=' is 28 characters: the number is at column 29.
    assert (error.line, error.col) == (2, 29)
    assert "10000" in error.message


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_the_axis_prefix_error_shows_a_snippet():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\nperson b "B" x: below a\n')

    [error] = caught.value.errors
    assert error.snippet == 'person b "B" x: below a\n' + " " * 13 + "^^"

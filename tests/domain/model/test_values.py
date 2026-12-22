import pytest

from vellum.domain.model.invalid import EmptyText, LengthOutOfRange
from vellum.domain.model.values import Description, Length, Name


@pytest.mark.parametrize(("text", "word"), [(Name, "name"), (Description, "description")])
def test_a_name_and_a_description_are_never_empty(text, word):
    with pytest.raises(EmptyText) as caught:
        text("")

    assert str(caught.value) == f"the {word} is empty"


@pytest.mark.parametrize("value", [-1, 10001, float("nan"), float("inf")])
def test_a_length_is_between_0_and_10000(value):
    with pytest.raises(LengthOutOfRange) as caught:
        Length(value)

    assert str(caught.value) == "a length must be from 0 to 10000"


@pytest.mark.parametrize("value", [0, 10000])
def test_a_length_can_be_either_limit(value):
    assert Length(value).value == value

import pytest

from vellum.domain.model.invalid import EmptyText
from vellum.domain.model.values import Description, Name


@pytest.mark.parametrize(("text", "word"), [(Name, "name"), (Description, "description")])
def test_a_name_and_a_description_are_never_empty(text, word):
    with pytest.raises(EmptyText) as caught:
        text("")

    assert str(caught.value) == f"the {word} is empty"

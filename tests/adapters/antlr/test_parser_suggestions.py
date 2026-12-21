"""Errors carry a source snippet (the line plus carets under the offending
token) and, for a near-miss name, a "did you mean" suggestion."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError


def _error(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    [error] = caught.value.errors
    return error


def test_misspelled_placement_target_suggests_the_declared_id_with_a_snippet():
    error = _error('person reader "Reader"\nperson admin "Admin" below reder\n')

    # 'person admin "Admin" below ' is 27 characters: 'reder' starts at col 28.
    assert (error.line, error.col) == (2, 28)
    assert error.suggestion == "reader"
    assert error.snippet == (
        'person admin "Admin" below reder\n'
        + " " * 27 + "^^^^^"
    )


def test_misspelled_relationship_target_is_reported_at_the_target():
    error = _error(
        'person reader "Reader"\ncontainer tui "TUI client"\nreader -> tiu "Uses"\n'
    )

    # 'reader -> ' is 10 characters: 'tiu' starts at col 11.
    assert (error.line, error.col) == (3, 11)
    assert error.suggestion == "tui"
    assert error.snippet == 'reader -> tiu "Uses"\n' + " " * 10 + "^^^"


def test_misspelled_shape_suggests_the_shape():
    error = _error('container c "C" shape=terminl\n')

    # 'container c "C" shape=' is 22 characters: the value starts at col 23.
    assert (error.line, error.col) == (1, 23)
    assert error.suggestion == "terminal"
    assert "terminl" in error.message
    assert error.snippet == 'container c "C" shape=terminl\n' + " " * 22 + "^" * 7


def test_misspelled_side_hint_suggests_the_side():
    error = _error('person a "A"\nperson b "B"\na -> b "Uses" from=rigth\n')

    # 'a -> b "Uses" from=' is 19 characters: the value starts at col 20.
    assert (error.line, error.col) == (3, 20)
    assert error.suggestion == "right"


def test_misspelled_keyword_is_reported_at_the_keyword_with_a_suggestion():
    error = _error('person reader "Reader"\npersn admin "Admin"\n')

    assert (error.line, error.col) == (2, 1)
    assert error.suggestion == "person"
    assert error.snippet == 'persn admin "Admin"\n^^^^^'


def test_every_syntax_error_carries_a_snippet():
    error = _error('person reader "Reader"\nperson admin Admin\n')

    assert error.snippet == "person admin Admin\n" + " " * 13 + "^^^^^"


@pytest.mark.xfail(strict=True, reason="red")
@pytest.mark.parametrize(
    "source, length",
    [
        ('person a "A" colr=#fff\n', len("colr")),
        ('person a "A" color=#zzzz\n', len("#zzzz")),
        ('container c "C" shape=terminl\n', len("terminl")),
        ('person reader "Reader"\nperson admin "Admin" below reder\n', len("reder")),
        ('persn admin "Admin"\n', len("persn")),
        ('person reader "Reader"\nperson admin Admin\n', len("Admin")),
        ("person a\nperson b \"B\"\n", 1),
        ("person a", 1),
    ],
)
def test_every_error_carries_the_length_of_the_token_it_concerns(source, length):
    assert _error(source).length == length

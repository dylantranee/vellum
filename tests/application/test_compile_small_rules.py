"""Rules the grammar accepts but the language does not: a theme with nothing
to set, a kind themed twice, an arrow drawn twice, empty text, unknown
escapes, wrongly quoted values, no room for an arrow, and the coordinate
limit."""

import pytest

PAIR = 'person a "A"\nperson b "B" right-of a\n'


def _errors(result):
    return [(e.line, e.col, e.message) for e in result.errors]


@pytest.mark.xfail(strict=True)
def test_a_theme_with_no_attribute_is_reported_just_after_its_kind(compile_diagram):
    [error] = compile_diagram.execute("theme person\n").errors

    assert (error.line, error.col, error.message) == (
        1,
        13,
        "expected an attribute after 'theme person'",
    )
    assert (error.suggestion, error.hint) == (None, None)


@pytest.mark.xfail(strict=True)
def test_a_kind_themed_twice_is_reported_at_the_second_kind(compile_diagram):
    result = compile_diagram.execute("theme person color=#111\ntheme person color=#222\n")

    assert _errors(result) == [(2, 7, "person is already themed on line 1")]


@pytest.mark.xfail(strict=True)
def test_the_same_arrow_twice_is_reported_at_the_second_source(compile_diagram):
    result = compile_diagram.execute(f'{PAIR}a -> b "x"\na -> b "x"\n')

    assert _errors(result) == [(4, 1, 'a -> b "x" is already drawn on line 3')]


def test_two_arrows_between_the_same_elements_with_different_descriptions_are_fine(
    compile_diagram,
):
    assert compile_diagram.execute(f'{PAIR}a -> b "x"\na -> b "y"\n').errors == ()


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize(
    "source, position, message",
    [
        ('person a ""\n', (1, 10), "the name is empty"),
        (f'{PAIR}a -> b ""\n', (3, 8), "the description is empty"),
    ],
)
def test_an_empty_name_or_description_is_reported_at_the_quotes(
    compile_diagram, source, position, message
):
    assert _errors(compile_diagram.execute(source)) == [(*position, message)]


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize(
    "source, col, escape",
    [
        ('person a "A\\q"\n', 12, "\\q"),
        ('person a "\\n"\n', 11, "\\n"),
    ],
)
def test_an_unknown_escape_is_reported_at_its_backslash(compile_diagram, source, col, escape):
    [error] = compile_diagram.execute(source).errors

    assert (error.line, error.col, error.length) == (1, col, 2)
    assert error.message == f"unknown escape '{escape}'; use \\\" or \\\\"


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize(
    "source, col, message, hint",
    [
        ('person a "A" desc=hello\n', 19, "desc takes text in quotes", 'write "hello"'),
        ('person a "A" desc=42\n', 19, "desc takes text in quotes", 'write "42"'),
        ('container a "A" tech=5\n', 22, "tech takes text in quotes", 'write "5"'),
        ('person a "A" color="#fff"\n', 20, "color takes a value without quotes", "write #fff"),
        (
            'container a "A" shape="database"\n',
            23,
            "shape takes a value without quotes",
            "write database",
        ),
    ],
)
def test_a_wrongly_quoted_value_is_reported_with_the_value_written_right(
    compile_diagram, source, col, message, hint
):
    [error] = compile_diagram.execute(source).errors

    assert (error.line, error.col, error.message, error.hint) == (1, col, message, hint)


@pytest.mark.xfail(strict=True)
def test_no_gap_between_two_elements_an_arrow_joins_is_a_warning_at_the_gap(compile_diagram):
    result = compile_diagram.execute('person a "A"\nperson b "B" right-of a gap=0\na -> b "x"\n')

    assert result.svg is not None
    assert (2, 29, 1, "no room for the arrow a -> b") in [
        (w.line, w.col, w.length, w.message) for w in result.warnings
    ]


def test_no_gap_between_two_elements_no_arrow_joins_is_fine(compile_diagram):
    result = compile_diagram.execute('person a "A"\nperson b "B" right-of a gap=0\n')

    assert result.warnings == ()


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize("axis", ["x", "y"])
def test_a_coordinate_has_the_same_limit_as_a_gap(compile_diagram, axis):
    result = compile_diagram.execute(f'person a "A" {axis}: 20000\n')

    assert _errors(result) == [(1, 17, f"{axis} must be at most 10000")]

"""Model errors, notes and warnings name what they concern in quotes and say
where to look, without repeating the underlined text."""

import pytest

THROUGH_B = (
    'person a "A" x: 0 y: 0\n'
    'person b "B" x: 300 y: 0\n'
    'person c "C" x: 600 y: 0\n'
    'a -> c "goes through b with a long description label"\n'
)


def _errors(result):
    return [(e.line, e.col, e.length, e.message, e.hint) for e in result.errors]


@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'person a "A"\na -> zzz "x"\n',
            (2, 6, 3, "unknown element 'zzz'", "declare it with person, container or system"),
        ),
        ('person a "A" desc="x" desc="y"\n', (1, 23, 4, "'desc' is already set", None)),
        ('person a "A" below a\n', (1, 20, 1, "'a' cannot be placed against itself", None)),
        (
            'person a "A"\nperson b "B" below a above a\n',
            (2, 22, 5, "'b' is already placed on the y axis", None),
        ),
    ],
)
def test_model_errors_name_what_they_concern(compile_diagram, source, expected):
    assert _errors(compile_diagram.execute(source)) == [expected]


@pytest.mark.xfail(strict=True)
def test_a_near_miss_note_names_the_line_of_the_misspelt_reference(compile_diagram):
    result = compile_diagram.execute('person reader "R"\nperson b "B"\nb -> redaer "x"\n')

    assert [(n.line, n.col, n.message) for n in result.notes] == [
        (1, 8, "used as 'redaer' on line 3")
    ]


@pytest.mark.xfail(strict=True)
def test_a_reference_to_a_misspelt_declaration_notes_only_where_it_is_declared(compile_diagram):
    result = compile_diagram.execute(
        'container catalo "C"\nperson a "A" below catalog\nperson b "B" right-of catalog\n'
    )

    assert [(n.line, n.message) for n in result.notes] == [
        (2, "declared as 'catalo' on line 1"),
        (3, "declared as 'catalo' on line 1"),
    ]


@pytest.mark.xfail(strict=True)
def test_warnings_quote_the_element_in_the_way(compile_diagram):
    result = compile_diagram.execute(THROUGH_B)

    assert [w.message for w in result.warnings] == [
        "arrow a -> c crosses 'b'",
        "label of a -> c overlaps 'b'",
    ]

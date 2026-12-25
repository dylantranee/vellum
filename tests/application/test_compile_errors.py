from pathlib import Path

import pytest


def test_duplicate_id_is_reported_at_the_second_declaration(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'person reader "Again"\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert error.message == "'reader' is already declared on line 1"
    # Columns are 1-based: "person " is 7 characters, so the id starts at column 8.
    assert (error.line, error.col) == (2, 8)


def test_unknown_placement_target_is_reported_where_it_is_referenced(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'person admin "Admin" below redaer\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "unknown" in error.message
    assert "redaer" in error.message
    # 'person admin "Admin" below ' is 27 characters, so the reference is at column 28.
    assert (error.line, error.col) == (2, 28)


def test_placement_cycle_is_reported_at_the_reference_that_closes_it(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" right-of b\n'
        'person b "B" below a\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "cycle" in error.message
    # 'person b "B" below ' is 19 characters, so the closing reference is at column 20.
    assert (error.line, error.col) == (2, 20)


def test_second_constraint_on_one_axis_is_reported_as_a_conflict(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\n'
        'person b "B"\n'
        'person c "C" right-of a left-of b\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "x axis" in error.message
    # 'person c "C" right-of a ' is 24 characters: 'left-of' is at column 25.
    assert (error.line, error.col, error.length) == (3, 25, 7)


def test_person_overlapping_a_boundary_is_reported_at_its_declaration(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" {\n'
        '  container a "A"\n'
        '}\n'
        'person p "P" right-of a gap=20\n'
        'p -> a "uses"\n'
    )

    # The boundary reaches 80px right of a, so p (20px right of a) is inside it.
    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "'p'" in error.message and "'s'" in error.message
    assert (error.line, error.col) == (4, 8)


def test_layout_error_carries_a_snippet_of_the_declaration(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" {\n'
        '  container a "A"\n'
        '}\n'
        'person p "P" right-of a gap=20\n'
        'p -> a "uses"\n'
    )

    [error] = result.errors
    assert error.snippet == 'person p "P" right-of a gap=20\n' + " " * 7 + "^"


def test_errors_are_listed_in_source_order(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\n'
        'person bb "B" right-of a\n'
        'c -> b "x"\n'
        'person c "C" below d\n'
    )

    # Placements are checked before relationships, yet line 3 comes first:
    # 'c -> ' is 5 characters and 'person c "C" below ' is 19.
    assert [(e.line, e.col) for e in result.errors] == [(3, 6), (4, 20)]


MANGAHUB = Path(__file__).parents[1] / "fixtures" / "mangahub-no-views.c4"


def test_a_suggested_element_names_the_line_it_is_declared_on(compile_diagram):
    source = MANGAHUB.read_text(encoding="utf-8").replace(
        "backend -> catalog ", "backend -> catalg "
    )

    result = compile_diagram.execute(source)

    # 'catalog' is declared on line 21; 'backend -> ' is 11 characters.
    assert [
        (e.line, e.col, e.message, e.suggestion, e.suggestion_line) for e in result.errors
    ] == [
        (37, 12, "unknown element 'catalg'", "catalog", 21),
    ]


def test_a_suggested_attribute_has_no_line(compile_diagram):
    [error] = compile_diagram.execute('person a "A" colr=#fff\n').errors

    assert (error.suggestion, error.suggestion_line) == ("color", None)

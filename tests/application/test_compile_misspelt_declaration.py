"""docs/internals.md, "When errors are reported"."""

from pathlib import Path

import pytest

MANGAHUB = Path(__file__).parents[1] / "fixtures" / "mangahub-no-views.c4"


def _catalo() -> str:
    return MANGAHUB.read_text(encoding="utf-8").replace(
        'container catalog "', 'container catalo "'
    )


def test_three_references_to_a_misspelt_declaration_blame_the_declaration(compile_diagram):
    result = compile_diagram.execute(_catalo())

    # '  container ' is 12 characters: 'catalo' starts at column 13 of line 21.
    [error] = result.errors
    assert (error.line, error.col, error.length) == (21, 13, 6)
    assert error.message == "3 references use 'catalog', not 'catalo'"
    assert error.hint == "rename it 'catalog'"
    assert error.suggestion == "catalog"
    assert error.snippet.endswith("\n" + " " * 12 + "^^^^^^")


def test_the_references_to_a_misspelt_declaration_become_notes(compile_diagram):
    result = compile_diagram.execute(_catalo())

    note = "declared as 'catalo' on line 21"
    assert [(n.line, n.col, n.length, n.message) for n in result.notes] == [
        (27, 46, 7, note),
        (37, 12, 7, note),
        (39, 1, 7, note),
    ]


def test_check_reports_the_same_error_and_notes(compile_diagram):
    from vellum.adapters.antlr.parser import AntlrModelSourceParser
    from vellum.application.check_diagram import CheckDiagram
    from tests.fakes import FixedWidthTextLayout

    result = CheckDiagram(AntlrModelSourceParser(), FixedWidthTextLayout(10.0)).execute(_catalo())

    assert [(e.line, e.col) for e in result.errors] == [(21, 13)]
    assert [(n.line, n.col) for n in result.notes] == [(27, 46), (37, 12), (39, 1)]


def test_a_single_reference_keeps_its_error_and_notes_the_declaration(compile_diagram):
    result = compile_diagram.execute('person reader "R"\nperson admin "A" below redaer\n')

    # 'person admin "A" below ' is 23 characters: the reference is at column 24.
    [error] = result.errors
    assert (error.line, error.col, error.message) == (2, 24, "unknown element 'redaer'")
    assert (error.suggestion, error.suggestion_line, error.hint) == ("reader", 1, None)
    # 'person ' is 7 characters: 'reader' is declared at column 8.
    assert [(n.line, n.col, n.length, n.message) for n in result.notes] == [
        (1, 8, 6, "used as 'redaer' on line 2"),
    ]


def test_an_ambiguous_near_miss_keeps_the_errors_at_the_references(compile_diagram):
    # 'api' is as close to 'api1' as to 'api2'.
    result = compile_diagram.execute(
        'person api1 "A"\n'
        'person api2 "B"\n'
        'person c "C" below api\n'
        'person d "D" below api\n'
    )

    # 'person c "C" below ' is 19 characters: the references are at column 20.
    [error] = result.errors
    assert (error.line, error.col, error.message) == (3, 20, "unknown element 'api', used 2 times")
    assert [(n.line, n.col, n.message) for n in result.notes] == [(4, 20, "unknown element 'api'")]


def test_a_well_used_declaration_is_not_blamed(compile_diagram):
    # 'reader' has three references, the misspelling 'redaer' two.
    result = compile_diagram.execute(
        'person reader "R"\n'
        'person a "A" below reader\n'
        'person b "B" right-of reader\n'
        'container c "C" below redaer\n'
        'container d "D" right-of redaer\n'
        'a -> reader "Uses"\n'
    )

    [error] = result.errors
    assert (error.line, error.message) == (4, "unknown element 'redaer', used 2 times")
    assert error.suggestion == "reader"
    assert [(n.line, n.col, n.message) for n in result.notes] == [
        (1, 8, "used as 'redaer' on lines 4 and 5"),
        (5, 26, "unknown element 'redaer'"),
    ]


RENAMED = (
    'system shop "Shop" {\n  container api "Backend"\n  container backend_db "Database"\n'
    '  container web "Web"\n}\nweb -> backend "Calls"\nbackend -> backend_db "Reads"\n'
)


def test_an_id_renamed_only_where_it_is_declared_is_one_error_at_its_first_use(compile_diagram):
    result = compile_diagram.execute(RENAMED)

    [error] = result.errors
    assert (error.line, error.col) == (6, 8)
    assert error.message == "unknown element 'backend', used 2 times"
    assert error.suggestion is None
    assert error.hint == "declare it with person, system, container or component"


def test_a_declaration_that_is_itself_used_is_never_blamed(compile_diagram):
    result = compile_diagram.execute(
        'person reader "R"\nperson a "A"\nperson b "B"\na -> readr "x"\nb -> readr "y"\na -> reader "z"\n'
    )

    [error] = result.errors
    assert (error.line, error.suggestion) == (4, "reader")


@pytest.mark.parametrize("name", ["backend", "backends", "release"])
def test_a_different_word_is_no_near_miss(compile_diagram, name):
    [error] = compile_diagram.execute(
        f'person reader "R"\ncontainer backend_db "D"\nreader -> {name} "x"\n'
    ).errors

    assert error.suggestion is None


REUSED = (
    'system s "S" {\n  container backend "Backend" {\n    component catalog "Catalog"\n  }\n'
    '  container catalog "Catalog service"\n}\n'
)


@pytest.mark.parametrize(
    "line", ['backend -> catalog "Reads"', 'person p "P" below catalog', 'container web "Web" right-of catalog below catalog']
)
def test_what_a_twice_declared_id_is_used_for_adds_no_error(compile_diagram, line):
    [error] = compile_diagram.execute(REUSED + line + "\n").errors

    assert (error.line, error.message) == (5, "'catalog' is already declared on line 3")


def test_an_unknown_name_beside_a_twice_declared_id_is_still_an_error(compile_diagram):
    errors = compile_diagram.execute(REUSED + 'catalog -> nope "x"\n').errors

    assert [e.line for e in errors] == [5, 7]

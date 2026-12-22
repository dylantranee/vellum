"""A misspelt declaration is blamed instead of its references (docs/language.md,
"When errors are reported"): when two or more references use one undeclared
name and exactly one declared id, itself less used, is its near miss, the error
sits on that declaration and the references become notes."""

from pathlib import Path

import pytest

MANGAHUB = Path(__file__).parents[2] / "examples" / "mangahub.c4"


def _catalo() -> str:
    return MANGAHUB.read_text(encoding="utf-8").replace(
        'container catalog "', 'container catalo "'
    )


@pytest.mark.xfail(strict=True, reason="red")
def test_three_references_to_a_misspelt_declaration_blame_the_declaration(compile_diagram):
    result = compile_diagram.execute(_catalo())

    # '  container ' is 12 characters: 'catalo' starts at column 13 of line 21.
    [error] = result.errors
    assert (error.line, error.col, error.length) == (21, 13, 6)
    assert error.message == "3 references use 'catalog', not 'catalo'"
    assert error.hint == "rename it 'catalog'"
    assert error.suggestion == "catalog"
    assert error.snippet.endswith("\n" + " " * 12 + "^^^^^^")


@pytest.mark.xfail(strict=True, reason="red")
def test_the_references_to_a_misspelt_declaration_become_notes(compile_diagram):
    result = compile_diagram.execute(_catalo())

    note = "uses 'catalog'; declared as 'catalo' on line 21"
    assert [(n.line, n.col, n.length, n.message) for n in result.notes] == [
        (27, 46, 7, note),
        (37, 12, 7, note),
        (39, 1, 7, note),
    ]


@pytest.mark.xfail(strict=True, reason="red")
def test_check_reports_the_same_error_and_notes(compile_diagram):
    from vellum.adapters.antlr.parser import AntlrModelSourceParser
    from vellum.application.check_diagram import CheckDiagram
    from tests.fakes import FixedWidthTextLayout

    result = CheckDiagram(AntlrModelSourceParser(), FixedWidthTextLayout(10.0)).execute(_catalo())

    assert [(e.line, e.col) for e in result.errors] == [(21, 13)]
    assert [(n.line, n.col) for n in result.notes] == [(27, 46), (37, 12), (39, 1)]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_single_reference_keeps_its_error_and_notes_the_declaration(compile_diagram):
    result = compile_diagram.execute('person reader "R"\nperson admin "A" below redaer\n')

    # 'person admin "A" below ' is 23 characters: the reference is at column 24.
    [error] = result.errors
    assert (error.line, error.col, error.message) == (2, 24, "unknown element 'redaer'")
    assert (error.suggestion, error.suggestion_line, error.hint) == ("reader", 1, None)
    # 'person ' is 7 characters: 'reader' is declared at column 8.
    assert [(n.line, n.col, n.length, n.message) for n in result.notes] == [
        (1, 8, 6, "1 reference uses 'redaer'"),
    ]


@pytest.mark.xfail(strict=True, reason="red")
def test_an_ambiguous_near_miss_keeps_the_errors_at_the_references(compile_diagram):
    # 'api' is as close to 'api1' as to 'api2'.
    result = compile_diagram.execute(
        'person api1 "A"\n'
        'person api2 "B"\n'
        'person c "C" below api\n'
        'person d "D" below api\n'
    )

    # 'person c "C" below ' is 19 characters: the references are at column 20.
    assert [(e.line, e.col, e.message) for e in result.errors] == [
        (3, 20, "unknown element 'api'"),
        (4, 20, "unknown element 'api'"),
    ]
    assert [e.hint for e in result.errors] == [None, None]
    assert result.notes == ()


@pytest.mark.xfail(strict=True, reason="red")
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

    assert [(e.line, e.message) for e in result.errors] == [
        (4, "unknown element 'redaer'"),
        (5, "unknown element 'redaer'"),
    ]
    assert [(n.line, n.col, n.message) for n in result.notes] == [
        (1, 8, "2 references use 'redaer'"),
    ]

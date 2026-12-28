from pathlib import Path

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

MANGAHUB = (Path(__file__).parents[2] / "fixtures" / "mangahub-no-views.c4").read_text(
    encoding="utf-8"
)


def _errors(source: str) -> list[tuple[int, int, str]]:
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message) for e in caught.value.errors]


def _edit(line: int, old: str, new: str) -> str:
    lines = MANGAHUB.splitlines(keepends=True)
    assert old in lines[line - 1]
    lines[line - 1] = lines[line - 1].replace(old, new, 1)
    return "".join(lines)


def test_a_misspelt_container_keyword_inside_a_system_is_one_error():
    source = _edit(21, "container catalog", "contaner catalog")

    assert _errors(source) == [(21, 3, "unknown keyword 'contaner'")]


def test_two_broken_statements_are_two_errors_in_order():
    source = _edit(21, "container catalog", "contaner catalog")
    source = source.replace("admin   -> release", "admin   - release")

    assert _errors(source) == [
        (21, 3, "unknown keyword 'contaner'"),
        (31, 9, "unexpected character '-'"),
    ]


def test_an_unclosed_quote_is_one_error_for_its_statement():
    source = _edit(30, '"Uses the terminal UI"', '"Uses the terminal UI')

    assert _errors(source) == [(30, 23, "missing closing '\"'")]


@pytest.mark.parametrize("ending", ["\n", "\r\n"])
def test_a_backslash_at_the_end_of_a_line_leaves_the_string_unclosed_on_that_line(ending):
    source = f'person a "Ann\\{ending}person b "B"{ending}'

    assert _errors(source) == [(1, 10, "missing closing '\"'")]


def test_a_string_does_not_go_on_after_a_backslash_and_a_line_break():
    broken = [(1, 10, "missing closing '\"'"), (2, 4, "missing closing '\"'")]

    assert _errors('person a "Ann\\\nBob"\nperson b "B"\n') == broken
    assert _errors('person a "Ann\nBob"\nperson b "B"\n') == broken


def test_a_placement_without_its_target_is_one_error():
    source = _edit(12, "right-of reader", "right-of")

    assert _errors(source) == [(12, 16, "expected an element id after 'right-of'")]


def test_two_broken_relationships_on_consecutive_lines_are_two_errors():
    source = (
        'person a "A"\n'
        'person b "B"\n'
        "a -> b\n"
        "b -> \"x\"\n"
        'a -> b "ok"\n'
    )

    assert _errors(source) == [
        (3, 7, "expected a description in quotes"),
        (4, 6, "expected an element id after '->'"),
    ]


def test_a_broken_last_line_is_reported_with_the_ones_before_it():
    source = (
        'person a "A" right-of\n'
        'person b "B"\n'
        "a -> b"
    )

    assert _errors(source) == [
        (1, 22, "expected an element id after 'right-of'"),
        (3, 7, "expected a description in quotes"),
    ]


def test_a_broken_container_does_not_lose_the_rest_of_its_system():
    source = (
        'system s "S" {\n'
        '  container a "A" gap\n'
        '  container b "B"\n'
        "  contaner c \"C\"\n"
        "}\n"
        'person p "P" bogus\n'
    )

    assert _errors(source) == [
        (2, 19, "'gap' must follow right-of, left-of, above or below"),
        (4, 3, "unknown keyword 'contaner'"),
        (6, 19, "expected '->' after 'bogus'"),
    ]


def test_a_broken_system_line_does_not_report_its_closing_brace():
    source = (
        "system s S {\n"
        '  container a "A"\n'
        "}\n"
        'person p "P"\n'
    )

    # 'system s ' is 9 characters: the bare name is at column 10.
    assert _errors(source) == [(1, 10, 'expected a name in quotes, e.g. "S"')]


def test_each_container_outside_a_system_is_its_own_error():
    source = 'container a "A" {\n  component c "C"\n}\ncontainer b "B"\nprson p "P"\n'

    assert _errors(source) == [
        (1, 1, "a container goes inside a system"),
        (4, 1, "a container goes inside a system"),
        (5, 1, "unknown keyword 'prson'"),
    ]


def test_statements_after_an_unclosed_system_add_no_errors_of_their_own():
    source = (
        'system s "S" {\n'
        '  container a "A"\n'
        'person p "P"\n'
        'person q "Q"\n'
    )

    # '  container a "A"' is 17 characters: the '}' is missing at column 18.
    assert _errors(source) == [(2, 18, "missing '}' to close system 's'")]


def test_a_system_left_open_before_the_next_system_is_missing_its_brace():
    source = (
        'system s "S" {\n'
        '  container a "A"\n'
        'person p "P"\n'
        'system t "T" {\n'
        "}\n"
    )

    assert _errors(source) == [(2, 18, "missing '}' to close system 's'")]


@pytest.mark.parametrize(
    "broken, col, message",
    [
        ('person a "A" desc=', 19, "expected a value after 'desc='"),
        ('person a "A" right-of', 22, "expected an element id after 'right-of'"),
        ('person a "A" right-of b gap', 28, "missing '=' after 'gap'"),
        ("a ->", 5, "expected an element id after '->'"),
        ("a", 2, "expected '->' after 'a'"),
    ],
)
def test_a_token_missing_at_the_end_of_a_line_is_reported_just_after_the_token_before_it(
    broken, col, message
):
    assert _errors(f'{broken}\nperson b "B"\n') == [(1, col, message)]


@pytest.mark.parametrize(
    "next_line",
    ['person b "B"', 'system s "S"', 'a -> b "uses"'],
)
def test_a_theme_takes_its_kind_from_its_own_line_only(next_line):
    assert _errors(f"theme\n{next_line}\n") == [
        (1, 6, "expected person, system, container or component after 'theme'")
    ]


def test_a_misspelt_keyword_after_a_bare_theme_is_its_own_error():
    assert _errors('theme\npersn x "X"\n') == [
        (1, 6, "expected person, system, container or component after 'theme'"),
        (2, 1, "unknown keyword 'persn'"),
    ]


_DECLARED = 'person a "A"\nperson b "B"\nperson c "C"\nperson d "D"\n'


@pytest.mark.parametrize(
    "broken, col, message",
    [
        ("a ->", 5, "expected an element id after '->'"),
        ("a", 2, "expected '->' after 'a'"),
        ('person e "E" below', 19, "expected an element id after 'below'"),
        ('person e "E" color=', 20, "expected a value after 'color='"),
        ('c -> d "y" tech=', 17, "expected a value after 'tech='"),
    ],
)
def test_an_id_and_an_arrow_at_the_start_of_a_line_begin_a_relationship(broken, col, message):
    assert _errors(f'{_DECLARED}{broken}\nb -> a "x"\n') == [(5, col, message)]


@pytest.mark.parametrize(
    "broken, col, message",
    [
        ('person e "E" right-of a gap=', 29, "expected a number after 'gap='"),
        ("a -> b", 7, "expected a description in quotes"),
        ('a -> b "x" tech', 16, "missing '=' after 'tech'"),
    ],
)
def test_a_statement_broken_before_a_relationship_keeps_its_own_error(broken, col, message):
    assert _errors(f'{_DECLARED}{broken}\nc -> d "y"\n') == [(5, col, message)]


@pytest.mark.parametrize(
    "split",
    ['a -> b\n"uses"\ntech="HTTP"\n', 'a ->\nb "uses"\n', 'a\n-> b "uses"\n'],
)
def test_a_relationship_may_continue_on_the_next_lines(split):
    AntlrModelSourceParser().parse(f"{_DECLARED}{split}")

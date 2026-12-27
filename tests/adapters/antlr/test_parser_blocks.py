import time

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

P = 'person p "P"\n'
GROUP_LINES = "only people, systems, placement and arrows can go inside a group"


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message) for e in caught.value.errors]


def _hints(source: str):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message, e.suggestion or e.hint) for e in caught.value.errors]


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'system s "S" {\n  container c "C" {\n    component d "D"\n  container e "E"\n}\nperson p "P"\n',
            (3, 20, "missing '}' to close container 'c'"),
        ),
        (
            'system s "S" {\n  container c "C" {\n    component d "D"\n  }\nperson p "P"\n',
            (4, 4, "missing '}' to close system 's'"),
        ),
        (
            'system s "S" {\n  container c "C" {\n    component d "D"\nperson p "P"\ngroup "G" { }\n',
            (3, 20, "missing '}' to close container 'c'"),
        ),
        ('container c "C" {\n  component d "D"\n', (2, 18, "missing '}' to close container 'c'")),
        ('person p "P"\ngroup "G" {\n  p below q\n', (3, 12, "missing '}' to close group \"G\"")),
        ('group "G" {\nperson p "P"\n', (2, 13, "missing '}' to close group \"G\"")),
        (
            'group "G" {\nsystem s "S" {\n  container c "C"\n}\n',
            (4, 2, "missing '}' to close group \"G\""),
        ),
    ],
)
def test_an_unclosed_block_is_one_error_that_names_the_innermost(source, expected):
    assert _errors(source) == [expected]


def test_statements_after_an_unclosed_block_are_still_checked():
    source = f'{P}group "G" {{\n  p below q\ngroup "H" {{\n  person\n}}\nperson q\n'

    assert _errors(source) == [
        (3, 12, "missing '}' to close group \"G\""),
        (5, 9, "expected an element id after 'person'"),
        (7, 9, 'expected a name in quotes, e.g. "Q"'),
    ]


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'system s "S" {\n  container c "C" {\n    person p "P"\n  }\n}\n',
            (3, 5, "only components, placement and arrows can go inside a container"),
        ),
        (
            'system s "S" {\n  container c "C" {\n    component d "D"\n  }\n  component e "E"\n}\n',
            (5, 3, "only containers, placement and arrows can go inside a system"),
        ),
        (f"{P}group \"G\" {{\n  container c \"C\" {{\n  }}\n  p below p\n}}\n", (3, 3, GROUP_LINES)),
    ],
)
def test_a_statement_in_the_wrong_block_is_one_error(source, expected):
    assert _errors(source) == [expected]


def test_a_broken_container_statement_adds_no_errors_for_its_components():
    source = 'system s "S" {\n  container c C {\n    component d "D"\n  }\n  container e "E"\n}\nperson p\n'

    assert _errors(source) == [
        (2, 15, 'expected a name in quotes, e.g. "C"'),
        (7, 9, 'expected a name in quotes, e.g. "P"'),
    ]


def test_a_broken_attribute_does_not_hide_mistakes_in_the_block():
    source = 'system s "S" {\n  container c "C" tech= {\n    componnt d "D"\n  }\n}\n'

    assert _hints(source) == [
        (2, 25, "expected a value after 'tech='", None),
        (3, 5, "unknown keyword 'componnt'", "component"),
    ]


def test_an_unclosed_block_without_an_id_is_named_by_its_keyword():
    source = 'system s "S" {\n  container = "C" {\n    component d "D"\n'

    assert _errors(source)[0][:2] == (2, 13)


def test_a_block_on_a_component_is_one_error():
    source = (
        'system s "S" {\n  container c "C" {\n    component d "D" {\n      component f "F"\n    }\n'
        '    component e "E"\n  }\n}\n'
    )

    assert _errors(source) == [(3, 21, "unexpected '{'")]


@pytest.mark.parametrize(
    "line, expected",
    [
        ("p rigt-of q", (3, "unknown keyword 'rigt-of'", "right-of")),
        ("p belw q", (3, "unknown keyword 'belw'", "below")),
        ("p", (2, "expected '->' after 'p'", None)),
        ("p 100", (3, "expected '->' after 'p'", None)),
        ("p right-of", (11, "expected an element id after 'right-of'", None)),
        ("p ->", (5, "expected an element id after '->'", None)),
        ("p align-top q gap=20", (15, "'gap' must follow right-of, left-of, above or below", None)),
        ('p -> q "x" from', (16, "missing '=' after 'from'", None)),
    ],
)
@pytest.mark.parametrize("block", ['group "G"', 'system s "S"'])
def test_a_broken_line_in_braces_is_one_error(block, line, expected):
    source = f'{P}person q "Q"\n{block} {{\n{line}\nq above p\n}}\ngroup "H" {{ }}\n'

    assert _hints(source) == [(4, *expected)]


@pytest.mark.parametrize(
    "line, col",
    [
        ('person {0} "V"', 8),
        ("person {0}", 8),
        ('container {0} "V"', 11),
        ('system {0} "V"', 8),
        ('{0} -> p "x"', 1),
        ('p -> {0} "x"', 6),
        ('person q "Q" right-of {0}', 23),
        ('person q "Q" align-left {0} below p', 25),
    ],
)
def test_a_keyword_used_as_an_id_is_called_a_keyword(line, col):
    source = f'{P}{line.format("component")}\nperson z "Z"\n'

    assert _errors(source) == [(2, col, "'component' is a keyword")]


@pytest.mark.parametrize("line, col", [("p right-of {0}", 12), ('{0} -> p "x" from=left', 1), ('p -> {0} "x"', 6)])
@pytest.mark.parametrize("block", ['group "G"', 'system s "S"'])
def test_a_keyword_used_as_an_id_in_braces_is_called_a_keyword(block, line, col):
    source = f"{P}{block} {{\n{line.format('component')}\n}}\n"

    assert _errors(source) == [(3, col, "'component' is a keyword")]


def test_view_and_hide_are_ids_like_any_other():
    source = 'person view "V"\nperson hide "H" right-of view\nview -> hide "x"\n'

    model = AntlrModelSourceParser().parse(source).model

    assert [p.id.value for p in model.persons] == ["view", "hide"]


NO_VIEW = (
    "there is no 'view' statement; every drawing is made from the declarations",
    "put placement in the braces of what holds the boxes, and from= and to= on the arrow",
)


@pytest.mark.parametrize(
    "view",
    [
        "view landscape\n",
        "view context s\n",
        "view containers s {\n  c right-of p\n  hide p\n  p -> c from=left\n}\n",
        "view components c { }\n",
    ],
)
def test_a_view_as_it_used_to_be_written_is_one_error_and_the_next_statement_is_checked(view):
    source = f'{P}system s "S" {{\n  container c "C"\n}}\n{view}person q\n'
    last = source.count("\n")

    assert _hints(source) == [
        (5, 1, *NO_VIEW),
        (last, 9, 'expected a name in quotes, e.g. "Q"', None),
    ]


@pytest.mark.parametrize(
    "source, expected",
    [
        ('component c "C"\n', (1, 1, "a component goes inside a container", None)),
        (f"{P}p right-of q\n", (2, 3, "placement goes on a declaration or inside a group, system or container", None)),
        ("component c 'C'\n", (1, 13, "names use double quotes", None)),
        (
            'system s "S" {\n  container c "C" { } desc="x"\n}\n',
            (2, 23, "attributes of container 'c' go before '{'", None),
        ),
        ('container c "C" { } desc="x"\n', (1, 21, "attributes of container 'c' go before '{'", None)),
        (f'{P}container c "C" {{ }} below p\n', (2, 21, "placement of container 'c' goes before '{'", None)),
        (
            f'system s "S" {{\n  container c "C" {{ }} below p\n}}\n{P}',
            (2, 23, "placement of container 'c' goes before '{'", None),
        ),
    ],
)
def test_a_statement_outside_its_block_says_where_it_goes(source, expected):
    assert _hints(source) == [expected]


def test_a_misspelt_keyword_inside_an_unclosed_block_is_still_a_misspelt_keyword():
    source = 'system s "S" {\n  contaner c "C"\n'

    assert _hints(source)[0] == (2, 3, "unknown keyword 'contaner'", "container")


def test_a_theme_without_a_kind_names_every_element_kind():
    assert _errors(f"theme\n{P}") == [
        (1, 6, "expected person, system, container or component after 'theme'")
    ]


def test_blocks_with_thousands_of_mistakes_are_reported_in_seconds():
    source = 'system s "S" {\n' + '  containr c "C"\n' * 8000 + "}\ngroup \"G\" {\n" + '  persn p "P"\n' * 8000 + "}\n"
    start = time.perf_counter()

    assert len(_errors(source)) == 16000
    assert time.perf_counter() - start < 5

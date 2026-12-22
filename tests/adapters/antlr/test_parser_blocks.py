"""Mistakes in and around nested blocks: each is one error that names the
innermost block, and what follows the block is still checked."""

import time

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

P = 'person p "P"\n'
VIEW_LINES = "only placement, hide and arrows can go inside a view"
VIEW_KINDS = "expected landscape, context, containers or components after 'view'"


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
            'system s "S" {\n  container c "C" {\n    component d "D"\nperson p "P"\nview landscape { }\n',
            (3, 20, "missing '}' to close container 'c'"),
        ),
        ('container c "C" {\n  component d "D"\n', (2, 18, "missing '}' to close container 'c'")),
        (
            'system s "S"\nperson p "P"\nview context s {\n  s right-of p\nview landscape {\n  hide p\n}\n',
            (4, 15, "missing '}' to close 'view context s'"),
        ),
        (
            'person p "P"\nview landscape {\n  p x: 0\n',
            (3, 9, "missing '}' to close 'view landscape'"),
        ),
        ('view landscape {\nperson p "P"\n', (1, 17, "missing '}' to close 'view landscape'")),
        (
            'view landscape {\nsystem s "S" {\n  container c "C"\n}\n',
            (1, 17, "missing '}' to close 'view landscape'"),
        ),
    ],
)
def test_an_unclosed_block_is_one_error_that_names_the_innermost(source, expected):
    assert _errors(source) == [expected]


def test_statements_after_an_unclosed_block_are_still_checked():
    source = f'{P}view landscape {{\n  p x: 0\nview landscape {{\n  hide\n}}\nperson q\n'

    assert _errors(source) == [
        (3, 9, "missing '}' to close 'view landscape'"),
        (5, 7, "expected an element id after 'hide'"),
        (7, 9, 'expected a name in quotes, e.g. "Q"'),
    ]


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'system s "S" {\n  container c "C" {\n    person p "P"\n  }\n}\n',
            (3, 5, "only components can go inside a container"),
        ),
        (
            'system s "S" {\n  container c "C" {\n    component d "D"\n  }\n  component e "E"\n}\n',
            (5, 3, "only containers can go inside a system"),
        ),
        (
            'system s "S" {\n  view context s {\n    s x: 0\n  }\n  container c "C"\n}\n',
            (2, 3, "only containers can go inside a system"),
        ),
        ('view landscape {\n  person p "P"\n}\n', (2, 3, VIEW_LINES)),
        (f"{P}view landscape {{\n  container c \"C\" {{\n  }}\n  hide p\n}}\n", (3, 3, VIEW_LINES)),
    ],
)
def test_a_statement_in_the_wrong_block_is_one_error(source, expected):
    assert _errors(source) == [expected]


@pytest.mark.parametrize(
    "header, expected",
    [
        ("view", (1, 6, VIEW_KINDS)),
        ("view person s", (1, 6, VIEW_KINDS)),
        ('view context "s"', (1, 14, "expected an element id after 'context'")),
        ("view context s t", (1, 16, "a view takes one scope")),
        ("view context hide", (1, 14, "'hide' is a keyword")),
    ],
)
def test_a_broken_view_statement_adds_no_errors_for_its_block(header, expected):
    source = f'{header} {{\n  s right-of p\n  hide p\n  s -> p from=left\n}}\nsystem s "S"\n{P}'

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


@pytest.mark.parametrize("line", ["s right-of p", "s x: 0", "hide p"])
def test_a_view_without_its_opening_brace_is_one_error(line):
    source = f'{P}system s "S"\nview context s\n  {line}\n  s y: 0\n  hide p\n}}\nperson q\n'

    assert _errors(source) == [
        (4, 3, f"expected '{{' before '{line.split()[0]}'"),
        (8, 9, 'expected a name in quotes, e.g. "Q"'),
    ]


@pytest.mark.parametrize(
    "header, expected",
    [
        ("view context s }", (3, 16, "unexpected '}'")),
        ("view context s x:", (3, 16, "unexpected 'x:'")),
        ('view context s "S"', (3, 16, "unexpected '\"S\"'")),
    ],
)
def test_another_character_for_the_opening_brace_of_a_view_is_one_error(header, expected):
    source = f'{P}system s "S"\n{header}\n  s right-of p\n  hide p\n  p -> s from=left\n}}\n'

    assert _errors(source) == [expected]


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
        ("hdie p", (1, "unknown keyword 'hdie'", "hide")),
        ("p", (2, "expected a placement or '->' after 'p'", None)),
        ("p 100", (3, "expected a placement or '->' after 'p'", None)),
        ("hide", (5, "expected an element id after 'hide'", None)),
        ("hide p q", (8, "hide takes one element id", "write hide q on its own line")),
        ("right-of p", (1, "expected an element id before 'right-of'", None)),
        ("p right-of", (11, "expected an element id after 'right-of'", None)),
        ("p ->", (5, "expected an element id after '->'", None)),
        ('p x: 0 desc="x"', (8, "'desc' goes on the declaration, not in a view", None)),
        ("p x: 0 from=left", (8, "'from' goes on an arrow, a -> b", None)),
        ("p x: 0 gap=20", (8, "'gap' must follow right-of, left-of, above or below", None)),
        ("p -> q from", (12, "missing '=' after 'from'", None)),
    ],
)
def test_a_broken_view_line_is_one_error(line, expected):
    source = f'{P}person q "Q"\nview landscape {{\n{line}\nq x: 0\n}}\nview landscape {{ }}\n'

    assert _hints(source) == [(4, *expected)]


@pytest.mark.parametrize("word", ["view", "component", "hide"])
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
        ('person q "Q" align-left {0} x: 0', 25),
    ],
)
def test_a_keyword_used_as_an_id_is_called_a_keyword(word, line, col):
    assert _errors(f'{P}{line.format(word)}\nperson z "Z"\n') == [(2, col, f"'{word}' is a keyword")]


@pytest.mark.parametrize("word", ["view", "component", "hide"])
@pytest.mark.parametrize(
    "line, col",
    [("{0} right-of p", 1), ("p right-of {0}", 12), ("{0} -> p from=left", 1), ("p -> {0} to=left", 6), ("hide {0}", 6)],
)
def test_a_keyword_used_as_an_id_in_a_view_is_called_a_keyword(word, line, col):
    source = f"{P}view landscape {{\n{line.format(word)}\n}}\n"

    assert _errors(source) == [(3, col, f"'{word}' is a keyword")]


@pytest.mark.parametrize("word", ["view", "component", "hide"])
@pytest.mark.parametrize("line", ["{} right-of p", "{} -> p from=left"])
def test_a_keyword_as_an_element_id_in_a_view_on_one_line_says_so(line, word):
    assert _errors(f"{P}view landscape {{ {line.format(word)} }}\n") == [
        (2, 18, f"'{word}' is a keyword")
    ]


@pytest.mark.parametrize("rest", ["\n", " {\n}\n", '\nperson z "Z"\n'], ids=["end", "block", "statement"])
def test_view_as_the_scope_of_a_view_says_it_is_a_keyword(rest):
    assert _errors(f"{P}view context view{rest}") == [(2, 14, "'view' is a keyword")]


@pytest.mark.parametrize(
    "source, expected",
    [
        ('component c "C"\n', (1, 1, "a component goes inside a container", None)),
        (f"{P}hide p\n", (2, 1, "hide goes inside a view", None)),
        (f"{P}p right-of q\n", (2, 3, "placement goes on a declaration or inside a view", None)),
        ("viw landscape\n", (1, 1, "unknown keyword 'viw'", "view")),
        ("component c 'C'\n", (1, 13, "names use double quotes", None)),
        (
            'system s "S" {\n  container c "C" { } desc="x"\n}\n',
            (2, 23, "attributes of container 'c' go before '{'", None),
        ),
        ('container c "C" { } desc="x"\n', (1, 21, "attributes of container 'c' go before '{'", None)),
        (f'{P}container c "C" {{ }} below p\n', (2, 21, "placement of container 'c' goes before '{'", None)),
        (
            f'system s "S" {{\n  container c "C" {{ }} x: 0\n}}\n{P}',
            (2, 23, "placement of container 'c' goes before '{'", None),
        ),
    ],
)
def test_a_statement_outside_its_block_says_where_it_goes(source, expected):
    assert _hints(source) == [expected]


def test_a_misspelt_keyword_inside_an_unclosed_block_is_still_a_misspelt_keyword():
    source = 'system s "S" {\n  contaner c "C"\n'

    assert _hints(source)[0] == (2, 3, "unknown keyword 'contaner'", "container")


@pytest.mark.parametrize(
    "theme, col",
    [("theme", 6), ("theme view", 7)],
)
def test_a_theme_without_a_kind_names_every_element_kind(theme, col):
    assert _errors(f"{theme}\n{P}") == [
        (1, col, "expected person, system, container or component after 'theme'")
    ]


def test_blocks_with_thousands_of_mistakes_are_reported_in_seconds():
    source = 'system s "S" {\n' + '  containr c "C"\n' * 8000 + "}\nview landscape {\n" + "  p\n" * 8000 + "}\n"
    start = time.perf_counter()

    # A run of statements that cannot be read inside a block is one error.
    assert len(_errors(source)) == 8001
    assert time.perf_counter() - start < 5

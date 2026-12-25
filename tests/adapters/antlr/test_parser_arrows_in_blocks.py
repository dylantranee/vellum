"""An arrow may stand beside the elements it joins, and means the same there as outside."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError

INSIDE = (
    'person buyer "Buyer"\n'
    'group "Co" {\n'
    '  system bank "Bank"\n'
    '  bank -> shop "Pays out to"\n'
    '  system shop "Shop" {\n'
    '    container web "Web" right-of buyer\n'
    '    buyer -> web "Orders" tech="HTTPS" from=right\n'
    '    container api "API" {\n'
    '      component cart "Cart"\n'
    '      web -> cart "Adds to"\n'
    '      component store "Store" below cart\n'
    '      cart -> store\n        "Saves with"\n'
    "    }\n"
    '    web -> api "Calls"\n'
    "  }\n"
    "}\n"
    'shop -> bank "Settles with"\n'
)


def errors(source):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(source)
    return [(e.line, e.col, e.message, e.suggestion or e.hint) for e in caught.value.errors]


def test_arrows_in_blocks_are_the_arrows_of_the_file_in_source_order():
    parsed = AntlrModelSourceParser().parse(INSIDE)

    found = [(r.source.value, r.target.value, r.description.value) for r in parsed.model.relationships]
    assert found == [
        ("bank", "shop", "Pays out to"),
        ("buyer", "web", "Orders"),
        ("web", "cart", "Adds to"),
        ("cart", "store", "Saves with"),
        ("web", "api", "Calls"),
        ("shop", "bank", "Settles with"),
    ]
    assert [span.line for span in parsed.relationship_spans] == [4, 7, 10, 12, 15, 18]
    assert parsed.model.placement_of(parsed.model.containers[0].id).x is not None


def test_an_arrow_draws_the_same_inside_a_block_and_after_it(compile_diagram):
    model = 'person p "P"\nsystem s "S" {{\n  container a "A" right-of p\n{0}  container b "B" right-of a\n{1}}}\n{2}'
    first, second = 'p -> a "Uses"\n', 'a -> b "Calls"\n'

    inside = compile_diagram.execute(model.format(first, second, ""))
    after = compile_diagram.execute(model.format("", "", first + second))

    assert inside.errors == ()
    assert inside.drawings == after.drawings


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            'system s "S" {\n  container a "A"\n  a -> s "x"\n}\n',
            (3, 8, "'s' contains 'a'; no arrow can join them", None),
        ),
        (
            'system s "S" {\n  container a "A"\n  a -> bb "x"\n}\n',
            (3, 8, "unknown element 'bb'", "declare it with person, system, container or component"),
        ),
        ('system s "S" {\n  container a "A"\n  a -> s\n}\n', (3, 9, "expected a description in quotes", None)),
        ('group "G" {\n  a right-of b\n}\n', (2, 5, "placement goes on a declaration or inside a system, container or view", None)),
        ('system s "S" {\n  view -> s "x"\n}\n', (2, 3, "'view' is a keyword", None)),
        ('container c "C" {\n  componnt d "D"\n}\n', (2, 3, "unknown keyword 'componnt'", "component")),
        ('system s "S" {\n  contaner d "D"\n}\n', (2, 3, "unknown keyword 'contaner'", "container")),
        ('group "G" {\n  persn d "D"\n}\n', (2, 3, "unknown keyword 'persn'", "person")),
        ('system s "S" {\n  person p "P"\n}\n', (2, 3, "only containers, placement and arrows can go inside a system", None)),
        ('container c "C" {\n  person p "P"\n}\n', (2, 3, "only components, placement and arrows can go inside a container", None)),
        ('group "G" {\n  container c "C"\n}\n', (2, 3, "only people, systems and arrows can go inside a group", None)),
        (
            'person p "P"\nsystem s "S" {\n  container a "A"\n  p -> a "x"\nperson q "Q"\n',
            (4, 13, "missing '}' to close system 's'", None),
        ),
        ('system s "S" {\n  container a "A"\n  a -> a "x"\n', (3, 13, "missing '}' to close system 's'", None)),
    ],
)
def test_a_mistake_beside_an_arrow_in_a_block_is_one_error(source, expected):
    assert errors(source) == [expected]


def test_a_broken_line_in_a_block_leaves_its_arrows_checked():
    assert errors('system s "S" {\n  container a\n  a -> b\n  container c "C"\n}\n') == [
        (2, 14, 'expected a name in quotes, e.g. "A"', None),
        (3, 9, "expected a description in quotes", None),
    ]

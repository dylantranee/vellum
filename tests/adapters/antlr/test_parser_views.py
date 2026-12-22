"""View statements become views of the model, and the parsed diagram says where
their parts are."""

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError, SourceSpan, ZeroGap
from vellum.domain.model.values import (
    Absolute,
    ArrowSides,
    Axis,
    Direction,
    Directional,
    ElementId,
    Length,
    Placement,
    Side,
    ViewId,
    ViewKind,
)

MODEL = (
    'person reader "Reader"\n'
    'person admin "Admin"\n'
    'system shop "Shop" {\n'
    '  container web "Web"\n'
    '  container api "API" {\n'
    '    component orders "Orders"\n'
    "  }\n"
    "}\n"
    'system bank "Bank"\n'
    'reader -> web "Uses"\n'
    'web -> orders "Calls"\n'
    'shop -> bank "Pays with"\n'
)
AT = MODEL.count("\n")

READER, SHOP, WEB, API, BANK = (ElementId(i) for i in ("reader", "shop", "web", "api", "bank"))
CONTEXT = ViewId(ViewKind.CONTEXT, SHOP)
CONTAINERS = ViewId(ViewKind.CONTAINERS, SHOP)


def _parse(source: str):
    return AntlrModelSourceParser().parse(source)


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        _parse(source)
    return sorted((e.line, e.col, e.message, e.suggestion or e.hint) for e in caught.value.errors)


def _view_errors(views: str):
    """The errors of ``views`` after MODEL, with lines counted from its first."""
    return [(line - AT, *rest) for line, *rest in _errors(MODEL + views)]


def test_each_view_statement_is_a_view_in_source_order():
    parsed = _parse(MODEL + "view landscape\nview context shop\nview containers shop { }\nview components api\n")

    assert [v.id for v in parsed.model.views] == [
        ViewId(ViewKind.LANDSCAPE),
        CONTEXT,
        CONTAINERS,
        ViewId(ViewKind.COMPONENTS, API),
    ]
    assert list(parsed.view_spans) == [v.id for v in parsed.model.views]


def test_the_lines_of_a_view_place_hide_and_route_in_that_view_only():
    parsed = _parse(
        MODEL + "view containers shop {\n"
        "  web right-of reader gap=230\n"
        "  web y: 40\n"
        "  hide bank\n"
        "  reader -> web from=right to=left\n"
        "}\n"
        "view context shop\n"
    )

    containers, context = parsed.model.views
    assert containers.placement_of(WEB) == Placement(
        x=Directional(Direction.RIGHT_OF, READER, Length(230)), y=Absolute(Axis.Y, Length(40))
    )
    assert containers.hidden == {BANK}
    assert containers.sides == {(READER, WEB): ArrowSides(Side.RIGHT, Side.LEFT)}
    assert (dict(context.placements), context.hidden, dict(context.sides)) == ({}, frozenset(), {})


def test_a_view_may_stand_before_what_it_shows():
    parsed = _parse("view context shop { shop right-of reader }\n" + MODEL)

    assert [v.id for v in parsed.model.views] == [CONTEXT]


def test_the_spans_of_a_view_say_where_its_parts_are():
    parsed = _parse(
        MODEL + "view containers shop {\n"
        "  web right-of reader\n"
        "  web y: 40\n"
        "  hide bank\n"
        "  reader -> web from=right\n"
        "}\n"
        "view landscape\n"
    )

    spans = parsed.view_spans[CONTAINERS]
    assert spans.scope == SourceSpan(AT + 1, 16, 4)
    assert spans.placed == {WEB: SourceSpan(AT + 2, 2, 3)}
    assert spans.sides == {(READER, WEB): SourceSpan(AT + 5, 2, 13)}
    assert spans.references == (
        (WEB, SourceSpan(AT + 2, 2, 3)),
        (READER, SourceSpan(AT + 2, 15, 6)),
        (WEB, SourceSpan(AT + 3, 2, 3)),
        (BANK, SourceSpan(AT + 4, 7, 4)),
        (READER, SourceSpan(AT + 5, 2, 6)),
        (WEB, SourceSpan(AT + 5, 12, 3)),
    )
    assert parsed.view_spans[ViewId(ViewKind.LANDSCAPE)].scope == SourceSpan(AT + 7, 5, 9)


KINDS = "expected landscape, context, containers or components"


@pytest.mark.parametrize(
    "views, expected",
    [
        ("view container shop\n", (1, 6, f"unknown view 'container'; {KINDS}", "containers")),
        ("view component api\n", (1, 6, f"unknown view 'component'; {KINDS}", "components")),
        ("view contxt shop\n", (1, 6, f"unknown view 'contxt'; {KINDS}", "context")),
        ("view shop\n", (1, 6, f"unknown view 'shop'; {KINDS}", None)),
        ("view context\n", (1, 13, "expected a system after 'view context'", None)),
        ("view components {\n}\n", (1, 16, "expected a container after 'view components'", None)),
        ("view landscape shop\n", (1, 16, "a landscape view takes no scope", None)),
        ("view landscape zzz\n", (1, 16, "a landscape view takes no scope", None)),
        ("view context web\n", (1, 14, "'web' is a container; a context view takes a system", None)),
        ("view components shop\n", (1, 17, "'shop' is a system; a components view takes a container", None)),
        ("view context shp\n", (1, 14, "unknown element 'shp'", "shop")),
        (
            "view context shop\nview context shop { bank right-of shop }\n",
            (2, 14, f"view context shop is already declared on line {AT + 1}", None),
        ),
        ("view landscape\nview landscape\n", (2, 6, f"view landscape is already declared on line {AT + 1}", None)),
    ],
)
def test_a_mistake_in_a_view_statement_is_one_error(views, expected):
    assert _view_errors(views) == [expected]


@pytest.mark.parametrize(
    "line, expected",
    [
        ("web right-of web", (14, "'web' cannot be placed against itself", None)),
        ("web below admin above admin", (17, "'web' is already placed on the y axis", None)),
        ("web x: below admin", (5, "'below' places on the y axis; use 'y:'", None)),
        ("web x: 20000", (8, "x must be at most 10000", None)),
        ("web right-of admin gap=20000", (24, "gap must be at most 10000", None)),
        ("web right-of shop", (14, "place against a container of 'shop', not the system", None)),
        ("shop x: 0 y: 0", (1, "place a container of 'shop', not the system", None)),
        ("shop right-of admin", (1, "place a container of 'shop', not the system", None)),
        ("hide shop", (6, "'shop' is what the view shows; it cannot be hidden", None)),
        ("hide web hide web", (15, "'web' is already hidden", None)),
        ("reader -> web", (14, "expected from= or to= for reader -> web", None)),
        ("reader -> web from=lft", (20, "unknown side 'lft'; expected top, bottom, left or right", "left")),
        ("reader -> web tech=\"x\"", (15, "an arrow in a view has no 'tech'; expected from or to", None)),
        (
            'reader -> web "Uses"',
            (15, "an arrow in a view takes no description", "write the arrow outside the view"),
        ),
        ("reader -> web from=left from=left", (25, "'from' is already set", None)),
        ("reader -> shop from=left", (11, "relate to a container of 'shop', not the system", None)),
        ("web -> web from=left", (8, "'web' cannot relate to itself", None)),
        (
            "reader -> web from=left reader -> web to=left",
            (25, "the sides of reader -> web are already set", None),
        ),
        ("web right-of admn", (14, "unknown element 'admn'", "admin")),
        ("hide bnk", (6, "unknown element 'bnk'", "bank")),
    ],
)
def test_a_mistake_in_a_view_line_is_one_error(line, expected):
    assert _view_errors(f"view containers shop {{\n{line}\n}}\n") == [(2, *expected)]


def test_a_placement_cycle_in_a_view_is_reported_where_it_closes():
    assert _view_errors("view landscape {\n  bank right-of shop\n  shop right-of bank\n}\n") == [
        (3, 17, "placement cycle: shop, bank, shop", None)
    ]


def test_both_unknown_names_of_a_view_line_are_reported():
    assert [e[:3] for e in _view_errors("view context shop {\n  q1 right-of q2\n  q3 -> q4 from=left\n}\n")] == [
        (2, 3, "unknown element 'q1'"),
        (2, 15, "unknown element 'q2'"),
        (3, 3, "unknown element 'q3'"),
        (3, 9, "unknown element 'q4'"),
    ]


def test_a_broken_view_statement_does_not_blame_its_lines():
    assert _view_errors("view contxt shop {\n  shop right-of reader\n  hide bnk\n}\n") == [
        (1, 6, f"unknown view 'contxt'; {KINDS}", "context"),
        (3, 8, "unknown element 'bnk'", "bank"),
    ]


def test_a_view_of_a_declaration_with_an_error_adds_no_error():
    source = 'system s "S" color=#zz\nperson p "P"\nview context s {\n  s right-of p\n}\n'

    assert [e[:2] for e in _errors(source)] == [(1, 20)]


def test_views_over_the_limit_are_one_error():
    source = "".join(f'system s{i} "S"\nview context s{i}\n' for i in range(53))

    assert _errors(source) == [(102, 14, "a file has at most 50 views", None)]


def test_an_arrow_between_an_element_and_what_contains_it_is_an_error():
    assert _errors(MODEL + 'shop -> web "Has"\nview landscape\n') == [
        (AT + 1, 9, "'shop' contains 'web'; no arrow can join them", None)
    ]


def test_a_zero_gap_in_a_view_is_kept_with_its_place():
    parsed = _parse(MODEL + "view containers shop {\n  web right-of reader gap=0\n}\n")

    assert parsed.zero_gaps == {CONTAINERS: (ZeroGap(WEB, READER, SourceSpan(AT + 2, 26, 1)),)}


OUTSIDE = (
    'person a "A" x: 0\n'
    'person b "B" right-of a gap=300\n'
    'system s "S" right-of b\n'
    'a -> b "uses" from=right to=left\n'
)


def test_placement_and_sides_outside_the_first_view_are_one_error_and_notes():
    with pytest.raises(SourceError) as caught:
        _parse(OUTSIDE + "view context s\n")

    [error] = caught.value.errors
    assert (error.line, error.col, error.length) == (1, 14, 2)
    assert (error.message, error.hint) == ("'a' is placed outside a view", "move it into a view")
    assert [(n.line, n.col, n.length, n.message) for n in caught.value.notes] == [
        (2, 14, 8, "'b' is placed outside a view"),
        (3, 14, 8, "'s' is placed outside a view"),
        (4, 15, 4, "the sides of a -> b are set outside a view"),
        (4, 26, 2, "the sides of a -> b are set outside a view"),
    ]


def test_the_first_error_outside_a_view_is_the_first_in_the_source():
    with pytest.raises(SourceError) as caught:
        _parse('a -> b "uses" from=right\nview landscape\nperson a "A"\nperson b "B" below a\n')

    [error] = caught.value.errors
    assert (error.line, error.message) == (1, "the sides of a -> b are set outside a view")
    assert error.hint == "move them into a view"
    assert [n.line for n in caught.value.notes] == [4]


def test_a_broken_view_does_not_change_the_rules_of_its_file():
    source = 'system a "A"\nsystem b "B"\na -> b "uses"\nview contxt a\n'

    assert [e[:2] for e in _errors(source)] == [(4, 6)]


def test_two_placements_on_a_system_without_views_are_one_error():
    assert _errors('system s "S" x: 0 y: 0\n') == [(1, 14, "a system is placed in a view", None)]


def test_an_id_misspelt_where_it_is_declared_is_blamed_once_for_two_views():
    source = (
        'person p "P"\nsystem shp "S"\n'
        "view context shop {\n  shop right-of p\n}\n"
        "view containers shop\n"
    )
    with pytest.raises(SourceError) as caught:
        _parse(source)

    [error] = caught.value.errors
    assert (error.line, error.message, error.hint) == (2, "3 references use 'shop', not 'shp'", "rename it 'shop'")
    assert [(n.line, n.col, n.message) for n in caught.value.notes] == [
        (3, 14, "declared as 'shp' on line 2"),
        (4, 3, "declared as 'shp' on line 2"),
        (6, 17, "declared as 'shp' on line 2"),
    ]


def test_references_inside_views_keep_a_well_used_declaration_from_being_blamed():
    source = (
        'person p "P"\nsystem shop "S"\n'
        'p -> shp "a"\np -> shp "b"\n'
        "view context shop {\n  shop right-of p\n}\n"
    )

    assert [e[:3] for e in _errors(source)] == [
        (3, 6, "unknown element 'shp'"),
        (4, 6, "unknown element 'shp'"),
    ]


def test_placements_outside_a_view_keep_their_target_from_being_blamed():
    source = (
        'system shop "S"\n'
        'person p "P" right-of shop\nperson q "Q" below shop\n'
        'p -> shp "a"\nq -> shp "b"\n'
        "view landscape\n"
    )

    assert "unknown element 'shp'" in [e[2] for e in _errors(source)]

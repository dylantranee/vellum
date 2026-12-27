import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError, SourceSpan, ZeroGap
from vellum.domain.model.values import (
    Direction,
    Directional,
    ElementId,
    Length,
    Placement,
    Side,
    ViewId,
    ViewKind,
)

HEAD = (
    'person reader "Reader"\n'
    'person admin "Admin"\n'
    'system shop "Shop" {\n'
    '  container web "Web"\n'
    '  container api "API" {\n'
    '    component orders "Orders"\n'
    "  }\n"
)
TAIL = (
    "}\n"
    'system bank "Bank"\n'
    'reader -> web "Uses"\n'
    'web -> orders "Calls"\n'
    'shop -> bank "Pays with"\n'
)
AT = HEAD.count("\n")

READER, SHOP, WEB, API, BANK = (ElementId(i) for i in ("reader", "shop", "web", "api", "bank"))
CONTEXT = ViewId(ViewKind.CONTEXT, SHOP)
CONTAINERS = ViewId(ViewKind.CONTAINERS, SHOP)


def _parse(source: str):
    return AntlrModelSourceParser().parse(source)


def _errors(source: str):
    with pytest.raises(SourceError) as caught:
        _parse(source)
    return sorted((e.line, e.col, e.message, e.suggestion or e.hint) for e in caught.value.errors)


def _brace_errors(lines: str):
    """Lines are counted from the first of ``lines``, in the braces of the shop."""
    return [(line - AT, *rest) for line, *rest in _errors(HEAD + lines + TAIL)]


@pytest.mark.parametrize("written", ["x: 120 y: 80", "y: 80", "x: below a", "x:120", "y:"])
def test_a_coordinate_is_one_error_that_says_what_to_write(written):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(f'person a "A"\nperson b "B" {written}\nperson c "C"\n')

    [error] = caught.value.errors
    # 'person b "B" ' is 13 characters, so the prefix is at column 14.
    assert (error.line, error.col, error.length) == (2, 14, 2)
    assert error.message == (
        f"'{written[:2]}' is not a placement; use right-of, left-of, above or below"
    )


@pytest.mark.parametrize("word", ["align-top", "align-center"])
def test_an_align_word_from_an_older_file_is_one_error_that_names_the_placements(word):
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(f'person a "A"\nperson b "B" right-of a {word} a\nperson c "C"\n')

    [error] = caught.value.errors
    # 'person b "B" right-of a ' is 24 characters, so the word is at column 25.
    assert (error.line, error.col, error.length) == (2, 25, len(word))
    assert error.message == f"'{word}' is not a placement; use right-of, left-of, above or below"


def test_an_align_word_in_braces_is_one_error():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\ngroup "G" {\n  a align-left a\n}\n')

    assert [(e.line, e.col) for e in caught.value.errors] == [(3, 5)]


def test_a_coordinate_in_braces_is_one_error():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse('person a "A"\ngroup "G" {\n  a x: 0 y: 0\n}\n')

    assert [(e.line, e.col) for e in caught.value.errors] == [(3, 5)]


def test_gap_defaults_when_omitted_and_is_read_when_given():
    parsed = AntlrModelSourceParser().parse(
        'person a "A"\nperson b "B" below a gap=320\n'
    )

    assert parsed.model.placement_of(ElementId("b")) == Placement(
        y=Directional(Direction.BELOW, ElementId("a"), Length(320))
    )


def test_a_gap_above_10000_is_reported_at_the_number():
    with pytest.raises(SourceError) as caught:
        AntlrModelSourceParser().parse(
            'person a "A"\nperson b "B" right-of a gap=99999999999999999999999\n'
        )

    [error] = caught.value.errors
    # 'person b "B" right-of a gap=' is 28 characters: the number is at column 29.
    assert (error.line, error.col) == (2, 29)
    assert "10000" in error.message


def test_the_lines_in_braces_place_in_that_drawing_only():
    parsed = _parse(HEAD + "  web right-of reader gap=230\n  web below reader gap=40\n" + TAIL)

    def placed(view):
        return {box.element.id: box.placement for box in parsed.model.project(view).boxes}

    assert placed(CONTAINERS)[WEB] == Placement(
        x=Directional(Direction.RIGHT_OF, READER, Length(230)),
        y=Directional(Direction.BELOW, READER, Length(40)),
    )
    assert set(placed(CONTEXT).values()) == {Placement()}
    assert parsed.model.placement_of(WEB) == Placement()


def test_a_placement_in_braces_may_name_what_is_declared_later():
    parsed = _parse('group "G" {\n  person a "A"\n  shop right-of a\n}\nsystem shop "S"\n')

    boxes = parsed.model.project(ViewId(ViewKind.LANDSCAPE)).boxes
    assert {box.element.id: box.placement.x is not None for box in boxes} == {
        ElementId("a"): False,
        ElementId("shop"): True,
    }


def test_the_spans_of_the_lines_in_braces_say_where_their_parts_are():
    parsed = _parse(HEAD + "  web right-of reader\n  web below reader\n  api below web\n" + TAIL)

    spans = parsed.inside_spans[CONTAINERS]
    assert spans.scope == SourceSpan(3, 7, 4)
    assert spans.placed == {WEB: SourceSpan(AT + 1, 2, 3), API: SourceSpan(AT + 3, 2, 3)}
    assert spans.references == (
        (WEB, SourceSpan(AT + 1, 2, 3)),
        (READER, SourceSpan(AT + 1, 15, 6)),
        (WEB, SourceSpan(AT + 2, 2, 3)),
        (READER, SourceSpan(AT + 2, 12, 6)),
        (API, SourceSpan(AT + 3, 2, 3)),
        (WEB, SourceSpan(AT + 3, 12, 3)),
    )


@pytest.mark.parametrize(
    "line, expected",
    [
        ("web right-of web", (16, "'web' cannot be placed against itself", None)),
        ("web below admin above admin", (19, "'web' is already placed on the y axis", None)),
        ("web right-of admin gap=20000", (26, "gap must be at most 10000", None)),
        ("web right-of admn", (16, "unknown element 'admn'", "admin")),
    ],
)
def test_a_mistake_in_a_line_in_braces_is_one_error(line, expected):
    assert _brace_errors(f"  {line}\n") == [(1, *expected)]


def test_a_placement_cycle_in_braces_is_reported_where_it_closes():
    assert _brace_errors("  bank right-of web\n  web right-of bank\n") == [
        (2, 16, "placement cycle: web, bank, web", None)
    ]


def test_both_unknown_names_of_a_line_in_braces_are_reported():
    assert [e[:3] for e in _brace_errors("  q1 right-of q2\n")] == [
        (1, 3, "unknown element 'q1'"),
        (1, 15, "unknown element 'q2'"),
    ]


def test_the_braces_of_a_declaration_with_an_error_add_no_error():
    source = 'system s "S" color=#zz {\n  container c "C"\n  c right-of p\n}\nperson p "P"\n'

    assert [e[:2] for e in _errors(source)] == [(1, 20)]


def test_an_arrow_between_an_element_and_what_contains_it_is_an_error():
    assert _errors(HEAD + TAIL + 'shop -> web "Has"\n') == [
        ((HEAD + TAIL).count("\n") + 1, 9, "'shop' contains 'web'; no arrow can join them", None)
    ]


def test_a_zero_gap_in_braces_is_kept_with_its_place():
    parsed = _parse(HEAD + "  web right-of reader gap=0\n" + TAIL)

    assert parsed.inside_gaps == {CONTAINERS: (ZeroGap(WEB, READER, SourceSpan(AT + 1, 26, 1)),)}
    assert parsed.zero_gaps == ()


def test_placement_and_sides_stand_on_the_declaration_and_the_arrow():
    parsed = _parse('person a "A"\nsystem s "S" right-of a gap=300\na -> s "uses" from=right to=left\n')

    assert parsed.model.placement_of(ElementId("s")).x is not None
    [arrow] = parsed.model.relationships
    assert (arrow.from_side, arrow.to_side) == (Side.RIGHT, Side.LEFT)


def test_an_id_misspelt_where_it_is_declared_is_blamed_once_for_its_uses_in_braces():
    source = (
        'person p "P"\nsystem shp "S"\n'
        'group "G" {\n  person q "Q"\n  shop right-of p\n  shop below q\n}\n'
        'p -> shop "x"\n'
    )
    with pytest.raises(SourceError) as caught:
        _parse(source)

    [error] = caught.value.errors
    assert (error.line, error.message, error.hint) == (2, "3 references use 'shop', not 'shp'", "rename it 'shop'")
    assert [(n.line, n.col, n.message) for n in caught.value.notes] == [
        (5, 3, "declared as 'shp' on line 2"),
        (6, 3, "declared as 'shp' on line 2"),
        (8, 6, "declared as 'shp' on line 2"),
    ]


def test_references_in_braces_keep_a_well_used_declaration_from_being_blamed():
    source = (
        'person p "P"\nsystem shop "S"\n'
        'p -> shp "a"\np -> shp "b"\n'
        'group "G" {\n  person q "Q"\n  shop right-of p\n}\n'
    )

    assert [e[:3] for e in _errors(source)] == [
        (3, 6, "unknown element 'shp', used 2 times"),
    ]


def test_placements_on_declarations_keep_their_target_from_being_blamed():
    source = (
        'system shop "S"\n'
        'person p "P" right-of shop\nperson q "Q" below shop\n'
        'p -> shp "a"\nq -> shp "b"\n'
    )

    assert "unknown element 'shp', used 2 times" in [e[2] for e in _errors(source)]

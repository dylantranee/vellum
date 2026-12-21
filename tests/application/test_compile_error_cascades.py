"""A declaration that fails validation still declares its id: references to it
and its own placements add no errors of their own."""

import pytest


def _positions(result):
    return [(e.line, e.col, e.message.split(";")[0]) for e in result.errors]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_bad_colour_does_not_make_its_element_unknown(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" color=#zzz\n'
        'person b "B" right-of a\n'
        'a -> b "x"\n'
    )

    # 'person a "A" color=' is 19 characters: the colour starts at column 20.
    assert _positions(result) == [(1, 20, "invalid color '#zzz'")]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_bad_attribute_skips_the_declarations_own_placement(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" colr=#fff right-of b\n'
        'person b "B"\n'
    )

    # 'person a "A" ' is 13 characters: 'colr' starts at column 14.
    assert _positions(result) == [(1, 14, "unknown attribute 'colr' for a person")]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_bad_colour_skips_both_axis_placements(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" color=#zz x: right-of b y: below b\n'
        'person b "B"\n'
    )

    assert _positions(result) == [(1, 20, "invalid color '#zz'")]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_bad_system_does_not_make_it_or_its_containers_unknown(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" shape=box {\n'
        '  container c "C"\n'
        '}\n'
        'person p "P"\n'
        'p -> c "uses"\n'
    )

    # 'system s "S" ' is 13 characters: 'shape' starts at column 14.
    assert _positions(result) == [(1, 14, "unknown attribute 'shape' for a system")]


@pytest.mark.xfail(strict=True, reason="red")
def test_a_duplicate_declaration_does_not_place_the_first_one_again(compile_diagram):
    result = compile_diagram.execute(
        'person a "A" right-of b\n'
        'person a "A2" left-of b\n'
        'person b "B"\n'
    )

    assert _positions(result) == [(2, 8, "duplicate element id 'a'")]

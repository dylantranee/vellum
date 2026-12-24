import pytest

FRAME_AND_BOX = (
    'person a "Admin"\n'
    'system s "Shop" { container web "Web" right-of a gap=200 }\n'
    'system pay "Payments" right-of web gap=250\n'
    'a -> web "Runs"\n'
    'web -> pay "Charges cards"\n'
)


def test_a_system_without_braces_is_a_box_that_arrows_join(compile_diagram):
    result = compile_diagram.execute('person a "Admin"\nsystem s "Shop"\na -> s "uses"\n')

    assert (result.errors, result.warnings) == ((), ())
    assert "[Software System]" in result.svg
    assert (result.summary.systems, result.summary.relationships) == (1, 1)


def test_a_system_box_stands_beside_a_frame(compile_diagram):
    result = compile_diagram.execute(FRAME_AND_BOX)

    assert (result.errors, result.warnings) == ((), ())
    assert (result.summary.systems, result.summary.containers) == (2, 1)


@pytest.mark.parametrize("block", ["{}", "{\n}"])
def test_an_arrow_to_empty_braces_is_an_error_that_says_how_to_get_a_box(compile_diagram, block):
    [error] = compile_diagram.execute(f'person a "A"\na -> s "uses"\nsystem s "Shop" {block}\n').errors

    assert (error.line, error.col, error.message) == (2, 6, "'s' has no containers to relate to")
    assert error.hint == "remove its { } to draw it as a box"


def test_a_system_with_containers_has_no_hint_to_remove_its_braces(compile_diagram):
    [error] = compile_diagram.execute(
        'person a "A"\nsystem s "Shop" { container c "C" }\na -> s "uses"\n'
    ).errors

    assert error.hint is None


def test_empty_braces_in_a_view_have_no_hint_to_remove_them(compile_diagram):
    [error] = compile_diagram.execute(
        'person a "A"\nsystem s "Shop" {}\nview containers s {\n  a right-of s\n}\n'
    ).errors

    assert (error.message, error.hint) == ("'s' has no containers to place against", None)


def test_a_frame_cannot_be_placed(compile_diagram):
    [error] = compile_diagram.execute(
        'person a "A"\nsystem s "Shop" right-of a { container c "C" }\n'
    ).errors

    assert (error.line, error.col) == (2, 8)
    assert error.message == "place a container of 's', not the system"

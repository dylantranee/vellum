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
def test_a_system_with_empty_braces_is_drawn_like_one_without(compile_diagram, block):
    source = 'person a "A"\nsystem s "Shop" right-of a gap=200 {}\nperson b "B" below s\na -> s "uses"\ns -> b "tells"\n'

    result = compile_diagram.execute(source.format(f" {block}"))

    assert (result.errors, result.warnings) == ((), ())
    assert result.svg == compile_diagram.execute(source.format("")).svg


@pytest.mark.parametrize("arrow", ["a -> s", "s -> a"])
def test_an_arrow_to_a_frame_says_which_view_draws_it_as_a_box(compile_diagram, arrow):
    source = f'person a "A"\nsystem s "Shop" {{ container c "C" }}\n{arrow} "uses"\n'

    [error] = compile_diagram.execute(source).errors

    assert error.hint == "add view context s to draw it as a box"
    assert compile_diagram.execute(source + "view context s\n").errors == ()


def test_placing_against_a_frame_has_no_hint_to_add_a_view(compile_diagram):
    [error] = compile_diagram.execute(
        'system s "Shop" { container c "C" }\nperson a "A" below s\n'
    ).errors

    assert error.hint is None


def test_empty_braces_in_a_view_cannot_be_placed_against(compile_diagram):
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

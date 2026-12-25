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
def test_an_arrow_that_joins_a_frame_says_which_views_to_add(compile_diagram, arrow):
    source = f'person a "A"\nsystem s "Shop" {{ container c "C" }}\n{arrow} "uses"\n'

    [error] = compile_diagram.execute(source).errors

    assert error.hint == "add view context s for its arrows and view containers s for its containers"
    assert compile_diagram.execute(source + "view context s\nview containers s\n").errors == ()


def test_the_arrows_that_join_a_frame_are_one_error_for_each_frame(compile_diagram):
    errors = compile_diagram.execute(
        'person a "A"\n'
        'system s "Shop" { container c "C" }\n'
        'system t "Till" { container d "D" }\n'
        'a -> s "uses"\n'
        's -> a "tells"\n'
        'c -> t "calls"\n'
        't -> c "answers"\n'
        'a -> x "asks"\n'
    ).errors

    assert [(e.line, e.col, e.message) for e in errors] == [
        (4, 6, "'s' has containers, so an arrow that joins it needs a view"),
        (6, 6, "'t' has containers, so an arrow that joins it needs a view"),
        (8, 6, "unknown element 'x'"),
    ]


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

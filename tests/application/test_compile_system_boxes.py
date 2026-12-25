import pytest

def test_a_system_without_braces_is_a_box_that_arrows_join(compile_diagram):
    result = compile_diagram.execute('person a "Admin"\nsystem s "Shop"\na -> s "uses"\n')

    assert (result.errors, result.warnings) == ((), ())
    assert "[Software System]" in result.svg
    assert (result.summary.systems, result.summary.relationships) == (1, 1)


@pytest.mark.parametrize("block", ["{}", "{\n}"])
def test_a_system_with_empty_braces_is_drawn_like_one_without(compile_diagram, block):
    source = 'person a "A"\nsystem s "Shop" right-of a gap=200 {}\nperson b "B" below s\na -> s "uses"\ns -> b "tells"\n'

    result = compile_diagram.execute(source.format(f" {block}"))

    assert (result.errors, result.warnings) == ((), ())
    assert result.svg == compile_diagram.execute(source.format("")).svg


def test_empty_braces_in_a_view_cannot_be_placed_against(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\nsystem s "Shop" {}\nview containers s {\n  a right-of s\n}\n'
    )

    assert result.errors == ()
    assert "'s' has no containers to place against" in [w.message for w in result.warnings]

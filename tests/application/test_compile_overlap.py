import pytest


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_two_nodes_placed_on_top_of_each_other_are_reported_at_the_later_one(
    compile_diagram,
):
    result = compile_diagram.execute(
        'person a "A"\n'
        'person b "B" right-of a gap=10\n'
        'person c "C" right-of a gap=10\n'
    )

    assert result.svg is None
    [error] = result.errors
    assert "'c'" in error.message
    assert "'b'" in error.message
    assert "overlap" in error.message
    # "person " is 7 characters, so c's id starts at column 8.
    assert (error.line, error.col) == (3, 8)

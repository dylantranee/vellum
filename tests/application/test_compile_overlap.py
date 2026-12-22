import pytest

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


@pytest.mark.xfail(strict=True, reason="systems are not checked against each other")
def test_two_systems_whose_boundaries_overlap_are_reported_at_the_member_placed_there(
    compile_diagram,
):
    result = compile_diagram.execute(
        'system s1 "S1" {\n'
        '  container a "A"\n'
        '}\n'
        'system s2 "S2" {\n'
        '  container b "B" right-of a\n'
        '}\n'
    )

    assert result.svg is None
    [error] = result.errors
    assert error.message == "system 's2' overlaps system 's1'"
    # "  container " is 12 characters, so b's id starts at column 13.
    assert (error.line, error.col) == (5, 13)

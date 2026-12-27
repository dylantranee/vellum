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


def test_a_boundary_overlap_caused_by_a_member_placement_is_reported_at_that_member(
    compile_diagram,
):
    result = compile_diagram.execute(
        'person p "P"\n'
        'system s "S" {\n'
        '  container a "A" below p gap=10\n'
        '}\n'
        'p -> a "uses"\n'
    )

    [error] = result.errors
    assert error.message == "'p' overlaps system 's'"
    assert (error.line, error.col) == (3, 13)


def test_a_node_overlap_is_reported_at_the_placed_node_not_the_unplaced_one(compile_diagram):
    [error] = compile_diagram.execute('container a "A"\ncontainer b "B"\nperson p "P" right-of a gap=10\n').errors

    assert (error.line, error.col) == (3, 8)


def test_an_overlap_in_two_generated_views_is_one_error(compile_diagram):
    [error] = compile_diagram.execute(
        'person p "P"\nperson q "Q" right-of p gap=10\nperson r "R" right-of p gap=20\n'
        'system s "S" { container a "A" }\n'
        'p -> a "uses"\nq -> a "uses"\nr -> a "uses"\n'
    ).errors

    assert (error.line, error.col) == (3, 8)

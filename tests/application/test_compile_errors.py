def test_duplicate_id_is_reported_at_the_second_declaration(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'person reader "Again"\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "reader" in error.message
    assert "duplicate" in error.message
    # Columns are 1-based: "person " is 7 characters, so the id starts at column 8.
    assert (error.line, error.col) == (2, 8)


def test_unknown_placement_target_is_reported_where_it_is_referenced(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader"\n'
        'person admin "Admin" below redaer\n'
    )

    assert result.svg is None
    assert len(result.errors) == 1
    error = result.errors[0]
    assert "unknown" in error.message
    assert "redaer" in error.message
    # 'person admin "Admin" below ' is 27 characters, so the reference is at column 28.
    assert (error.line, error.col) == (2, 28)

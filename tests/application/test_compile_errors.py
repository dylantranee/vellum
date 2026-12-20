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

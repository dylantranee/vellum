"""A system is drawn as a boundary, not a node, so it cannot be a relationship
endpoint or a placement target. Both are reported at the offending reference."""

import pytest


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_relationship_to_a_system_is_reported_at_the_system_reference(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\n'
        'system s "S" { container c "C" }\n'
        'a -> s "uses"\n'
    )

    assert result.svg is None
    [error] = result.errors
    assert "'s'" in error.message
    assert "system" in error.message
    # "a -> " is 5 characters, so the target starts at column 6.
    assert (error.line, error.col) == (3, 6)

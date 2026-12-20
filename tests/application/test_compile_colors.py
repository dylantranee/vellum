import pytest


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_invalid_inline_color_is_reported_at_the_color_value(compile_diagram):
    result = compile_diagram.execute('person a "A" color=#zzz\n')

    assert result.svg is None
    [error] = result.errors
    assert error.message == "invalid color '#zzz'; expected #rgb or #rrggbb"
    # 'person a "A" color=' is 19 characters, so the value starts at column 20.
    assert (error.line, error.col) == (1, 20)

import pytest


def test_invalid_inline_color_is_reported_at_the_color_value(compile_diagram):
    result = compile_diagram.execute('person a "A" color=#zzz\n')

    assert result.svg is None
    [error] = result.errors
    assert error.message == "invalid color '#zzz'; expected #rgb or #rrggbb"
    # 'person a "A" color=' is 19 characters, so the value starts at column 20.
    assert (error.line, error.col) == (1, 20)


NAMES = {
    "green": "#3b7a1e",
    "blue": "#2f62b8",
    "orange": "#b35900",
    "red": "#b8152f",
    "purple": "#7a3e9d",
    "teal": "#0b7285",
    "magenta": "#b0247a",
    "brown": "#7a5230",
    "grey": "#444444",
}


@pytest.mark.parametrize("name, value", [*NAMES.items(), ("gray", NAMES["grey"])])
def test_a_color_name_draws_as_its_hex_value(compile_diagram, name, value):
    source = 'person a "A" color={0}\nsystem s "S" {{ container c "C" }}\ntheme container color={0}\na -> c "uses"\n'

    named = compile_diagram.execute(source.format(name))

    assert named.errors == ()
    assert named.svg == compile_diagram.execute(source.format(value)).svg


def _luminance(value):
    channels = [int(value[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


@pytest.mark.parametrize("value", NAMES.values())
def test_a_named_color_is_readable_as_text_on_white(value):
    assert 1.05 / (_luminance(value) + 0.05) >= 4.5


def test_an_unknown_color_name_lists_the_known_ones(compile_diagram):
    [error] = compile_diagram.execute('person a "A" color=yellow\n').errors

    assert error.message == (
        "unknown color 'yellow'; expected green, blue, orange, red, purple, teal, magenta,"
        " brown, grey or #rrggbb"
    )
    assert (error.line, error.col, error.suggestion) == (1, 20, None)


@pytest.mark.parametrize("source", ['person a "A" color=gren\n', "theme person color=gren\n"])
def test_a_misspelt_color_name_suggests_the_name(compile_diagram, source):
    [error] = compile_diagram.execute(source).errors

    assert error.suggestion == "green"


def test_a_color_name_is_still_an_id(compile_diagram):
    result = compile_diagram.execute('person green "G" color=green\nsystem red "R"\ngreen -> red "uses"\n')

    assert result.errors == ()

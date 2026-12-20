from tests.svgquery import parse_svg


def test_container_renders_as_box_with_technology_meta(compile_diagram):
    result = compile_diagram.execute(
        'container api "API" tech="Go, Gin" desc="Serves the REST API."'
    )

    assert result.errors == ()
    api = parse_svg(result.svg).node("api")
    assert api.kind == "container"
    assert api.shape == "box"
    assert api.lines("name") == ["API"]
    assert api.lines("meta") == ["[Container: Go, Gin]"]
    assert " ".join(api.lines("desc")) == "Serves the REST API."


def test_container_without_technology_has_plain_container_meta(compile_diagram):
    result = compile_diagram.execute('container api "API"')

    assert result.errors == ()
    api = parse_svg(result.svg).node("api")
    assert api.lines("meta") == ["[Container]"]
    assert api.lines("desc") == []

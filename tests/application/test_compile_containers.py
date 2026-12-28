from tests.whole import containers, in_system


def test_container_renders_as_box_with_technology_meta(compile_diagram):
    result = compile_diagram.execute(
        in_system('container api "API" tech="Go, Gin" desc="Serves the REST API."')
    )

    assert result.errors == ()
    api = containers(result).node("api")
    assert api.kind == "container"
    assert api.shape == "box"
    assert api.lines("name") == ["API"]
    assert api.lines("meta") == ["[Container: Go, Gin]"]
    assert " ".join(api.lines("desc")) == "Serves the REST API."


def test_container_without_technology_has_plain_container_meta(compile_diagram):
    result = compile_diagram.execute(in_system('container api "API"'))

    assert result.errors == ()
    api = containers(result).node("api")
    assert api.lines("meta") == ["[Container]"]
    assert api.lines("desc") == []


def test_terminal_container_keeps_terminal_shape(compile_diagram):
    result = compile_diagram.execute(in_system('container cli "Release CLI" tech="Go" shape=terminal'))

    assert result.errors == ()
    cli = containers(result).node("cli")
    assert cli.shape == "terminal"
    assert cli.lines("name") == ["Release CLI"]
    assert ">_" in "".join(cli.el.itertext())


def test_browser_container_keeps_browser_shape(compile_diagram):
    result = compile_diagram.execute(in_system('container tui "TUI client" tech="Go, tview" shape=browser'))

    assert result.errors == ()
    tui = containers(result).node("tui")
    assert tui.shape == "browser"
    assert tui.lines("meta") == ["[Container: Go, tview]"]


def test_database_container_keeps_database_shape(compile_diagram):
    result = compile_diagram.execute(in_system('container db "backend.db" tech="SQLite" shape=database'))

    assert result.errors == ()
    db = containers(result).node("db")
    assert db.shape == "database"
    assert db.lines("name") == ["backend.db"]

from tests.svgquery import parse_svg

SOURCE = (
    'person reader "Reader" desc="Tracks manga and chats."\n'
    'system mangahub "MangaHub" {\n'
    '  container tui "TUI client" tech="Go, tview" right-of reader gap=140\n'
    '  container backend "Backend" right-of tui gap=190\n'
    '}\n'
    'reader -> tui "Uses"\n'
)


def test_system_renders_as_boundary_around_its_containers(compile_diagram):
    result = compile_diagram.execute(SOURCE)

    assert result.errors == ()
    doc = parse_svg(result.drawing("containers-mangahub").svg)
    assert len(doc.boundaries()) == 1
    boundary = doc.boundary("mangahub")
    assert boundary.kind == "system"
    assert boundary.lines("name") == ["MangaHub"]
    assert boundary.lines("meta") == ["[Software System]"]
    for id in ("tui", "backend"):
        node = doc.node(id)
        assert boundary.x < node.x and node.right < boundary.right
        assert boundary.y < node.y and node.bottom < boundary.bottom
    assert doc.node("reader").right < boundary.x

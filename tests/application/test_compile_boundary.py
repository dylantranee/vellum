import pytest

from tests.svgquery import parse_svg

SOURCE = (
    'person reader "Reader" desc="Tracks manga and chats."\n'
    'system mangahub "MangaHub" {\n'
    '  container tui "TUI client" tech="Go, tview" right-of reader gap=140\n'
    '  container backend "Backend" right-of tui gap=190\n'
    '}\n'
)


def test_system_renders_as_boundary_around_its_containers(compile_diagram):
    result = compile_diagram.execute(SOURCE)

    assert result.errors == ()
    doc = parse_svg(result.svg)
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


@pytest.mark.xfail(strict=True, reason="a system with no containers is not drawn")
@pytest.mark.parametrize("block", ["", " { }"])
def test_a_system_with_no_containers_is_drawn_around_its_label(compile_diagram, block):
    result = compile_diagram.execute(f'system s "Store"{block}\nperson p "P"\n')

    assert result.errors == ()
    doc = parse_svg(result.svg)
    boundary = doc.boundary("s")
    assert boundary.lines("name") == ["Store"]
    assert boundary.lines("meta") == ["[Software System]"]
    # The widest line, "[Software System]", is 170px; 20px inset on every side.
    assert boundary.w == 210
    assert boundary.h == pytest.approx(20 * 1.3 + 13 * 1.3 + 40)
    assert doc.node("p").right + 80 == boundary.x

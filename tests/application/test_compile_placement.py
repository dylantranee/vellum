from tests.svgquery import parse_svg


def test_right_of_with_gap_places_beside_and_centers_vertically(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader" desc="Tracks manga and chats."\n'
        'container tui "TUI client" right-of reader gap=140\n'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    reader, tui = doc.node("reader"), doc.node("tui")
    assert tui.x == reader.right + 140
    assert tui.y + tui.h / 2 == reader.y + reader.h / 2

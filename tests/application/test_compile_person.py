from tests.svgquery import parse_svg


def test_single_person_renders_as_node_with_name_and_description(compile_diagram):
    result = compile_diagram.execute(
        'person reader "Reader" desc="Tracks manga and chats."'
    )

    assert result.errors == ()
    doc = parse_svg(result.svg)
    assert len(doc.nodes()) == 1
    reader = doc.node("reader")
    assert reader.kind == "person"
    assert reader.shape == "person"
    assert reader.lines("name") == ["Reader"]
    assert reader.lines("meta") == ["[Person]"]
    assert " ".join(reader.lines("desc")) == "Tracks manga and chats."

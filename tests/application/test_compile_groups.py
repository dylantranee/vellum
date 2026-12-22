"""``group "Name" { ... }``: a dotted box in a landscape around the people and
systems of one organisation."""

import pytest

from tests.svgquery import label_rect, parse_svg

BANK = (
    'person buyer "Buyer"\n'
    'group "Big Bank" {\n'
    '  person clerk "Clerk"\n'
    '  system atm "ATM" { container app "App" }\n'
    "}\n"
    'system mail "Mail"\n'
    'buyer -> atm "Withdraws cash using"\n'
    'clerk -> atm "Refills"\n'
    'atm -> mail "Sends receipts with"\n'
)


def test_a_landscape_draws_a_group_around_its_members(compile_diagram):
    result = compile_diagram.execute(BANK + "view landscape\n")

    assert result.errors == ()
    doc = parse_svg(result.svg)
    [group] = doc.boundaries()
    assert (group.id, group.kind, group.lines()) == ("Big Bank", "group", ["Big Bank"])
    for id in ("clerk", "atm"):
        node = doc.node(id)
        assert group.x + 80 <= node.x and node.right <= group.right - 80
        assert group.y + 80 <= node.y and node.bottom <= group.bottom - 80
    for id in ("buyer", "mail"):
        node = doc.node(id)
        assert node.right <= group.x or group.right <= node.x


def test_a_group_is_dotted_with_the_rounded_corners_of_a_boundary(compile_diagram):
    [group] = parse_svg(compile_diagram.execute(BANK + "view landscape\n").svg).boundaries()
    [rect] = [el for el in group.el if el.tag.endswith("rect")]

    assert (rect.get("stroke-dasharray"), rect.get("stroke-linecap")) == ("0.1 6", "round")
    assert rect.get("rx") == "12"
    assert rect.get("stroke") == "#444444"


def test_other_views_draw_no_group(compile_diagram):
    result = compile_diagram.execute(BANK + "view landscape\nview context atm\nview containers atm\n")

    assert result.errors == ()
    kinds = {d.key: [b.kind for b in parse_svg(d.svg).boundaries()] for d in result.drawings}
    assert kinds == {"landscape": ["group"], "context-atm": [], "containers-atm": ["system"]}


def test_the_label_of_a_persons_arrow_stays_outside_the_group(compile_diagram):
    result = compile_diagram.execute(BANK + "view landscape { atm right-of buyer gap=500 clerk below atm }\n")

    assert (result.errors, result.warnings) == ((), ())
    doc = parse_svg(result.svg)
    x, _, w, _ = label_rect(doc.labels()["buyer->atm"])
    assert x + w <= doc.boundary("Big Bank").x


def test_an_outsider_placed_onto_a_group_is_an_error_at_its_line(compile_diagram):
    result = compile_diagram.execute(BANK + "view landscape {\n  clerk below atm\n  mail right-of atm gap=20\n}\n")

    [error] = result.errors
    assert (error.message, error.line) == ("'mail' overlaps group \"Big Bank\"", 12)


def test_two_groups_that_overlap_are_an_error(compile_diagram):
    source = (
        'group "A" { system a "A" }\ngroup "B" { system b "B" }\n'
        "view landscape {\n  b right-of a gap=100\n}\n"
    )

    [error] = compile_diagram.execute(source).errors
    assert (error.message, error.line) == ('group "B" overlaps group "A"', 4)


@pytest.mark.parametrize("views", ["", "view context atm\n"])
def test_a_group_without_a_landscape_warns_that_it_is_not_drawn(compile_diagram, views):
    source = 'person buyer "Buyer"\ngroup "Big Bank" { system atm "ATM" { container app "App" } }\n'

    result = compile_diagram.execute(source + 'buyer -> app "Uses"\n' + views)

    assert result.errors == ()
    assert [(w.message, w.line, w.col) for w in result.warnings if "group" in w.message] == [
        ('group "Big Bank" is not drawn; add view landscape', 2, 7)
    ]


def test_an_empty_group_warns(compile_diagram):
    result = compile_diagram.execute('system a "A"\ngroup "B" { }\nview landscape\n')

    assert [(w.message, w.line) for w in result.warnings] == [('group "B" has no people or systems', 2)]
    assert parse_svg(result.svg).boundaries() == []


def test_a_group_can_share_its_name_with_an_id(compile_diagram):
    result = compile_diagram.execute('group "atm" { system atm "ATM" }\nview landscape\n')

    assert result.errors == ()
    assert [b.id for b in parse_svg(result.svg).boundaries()] == ["atm"]

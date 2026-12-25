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
    doc = parse_svg(result.drawing("landscape").svg)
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
    [group] = parse_svg(compile_diagram.execute(BANK + "view landscape\n").drawing("landscape").svg).boundaries()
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

    assert result.errors == ()
    doc = parse_svg(result.drawing("landscape").svg)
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


@pytest.mark.parametrize(
    "views, context", [("", "context-atm"), ("view context mail\n", "context-mail")]
)
def test_a_group_makes_the_landscape(compile_diagram, views, context):
    result = compile_diagram.execute(BANK + views)

    assert (result.errors, result.warnings) == ((), ())
    assert [d.key for d in result.drawings] == ["landscape", context, "containers-atm"]
    assert result.drawing("landscape") == compile_diagram.execute(BANK + "view landscape\n").drawing("landscape")


def test_a_group_of_people_alone_makes_only_the_landscape(compile_diagram):
    result = compile_diagram.execute('group "Big Bank" {\n  person clerk "Clerk"\n}\n')

    assert (result.errors, result.warnings) == ((), ())
    [drawing] = result.drawings
    assert [b.id for b in parse_svg(drawing.svg).boundaries()] == ["Big Bank"]


def test_beside_a_landscape_the_context_leaves_out_what_its_system_is_not_joined_to(compile_diagram):
    source = BANK + 'system lab "Lab"\nmail -> lab "Asks"\n'

    def shown(text):
        return {n.id for n in parse_svg(compile_diagram.execute(text).drawing("context-atm").svg).nodes()}

    assert shown(source) == {"buyer", "clerk", "atm", "mail"}
    ungrouped = source.replace('group "Big Bank" {\n', "").replace("\n}\n", "\n")
    assert shown(ungrouped) == {"buyer", "clerk", "atm", "mail", "lab"}


PLACED = BANK.replace('"App" }\n', '"App" }\n  atm right-of buyer gap=500\n  mail right-of atm gap=300\n')


def test_placement_in_a_group_is_for_the_landscape_alone(compile_diagram):
    placed, plain = compile_diagram.execute(PLACED), compile_diagram.execute(BANK)
    view = compile_diagram.execute(
        BANK + "view landscape {\n  atm right-of buyer gap=500\n  mail right-of atm gap=300\n}\n"
    )

    assert (placed.errors, placed.warnings) == ((), ())
    assert placed.drawings == view.drawings
    assert placed.drawings[1:] == plain.drawings[1:]


def test_a_view_replaces_the_placement_in_a_group(compile_diagram):
    result = compile_diagram.execute(PLACED + "view landscape {\n  atm below buyer\n}\n")

    doc = parse_svg(result.drawing("landscape").svg)
    assert doc.node("atm").y > doc.node("buyer").bottom


@pytest.mark.parametrize(
    "line, expected",
    [
        ("atm right-of buyr", (4, 16, "unknown element 'buyr'")),
        ("atm right-of atm", (4, 16, "'atm' cannot be placed against itself")),
        ("app right-of buyer", (4, 3, "'app' is not in the landscape")),
        ("clerk below atm\n  mail right-of atm gap=20", (5, 3, "'mail' overlaps group \"Big Bank\"")),
    ],
)
def test_a_mistake_in_the_placement_of_a_group_is_reported_there(compile_diagram, line, expected):
    result = compile_diagram.execute(BANK.replace('  system atm', f"  {line}\n  system atm"))

    assert [(p.line, p.col, p.message) for p in (*result.errors, *result.warnings)] == [expected]


def test_two_groups_cannot_place_one_box_twice(compile_diagram):
    [error] = compile_diagram.execute(
        PLACED + 'group "Post" {\n  person clara "Clara"\n  atm left-of clara\n}\n'
    ).errors

    assert error.message == "'atm' is already placed on the x axis"


def test_an_empty_group_warns(compile_diagram):
    result = compile_diagram.execute('system a "A"\ngroup "B" { }\nview landscape\n')

    assert [(w.message, w.line) for w in result.warnings] == [('group "B" has no people or systems', 2)]
    assert parse_svg(result.drawing("landscape").svg).boundaries() == []


def test_a_group_can_share_its_name_with_an_id(compile_diagram):
    result = compile_diagram.execute('group "atm" { system atm "ATM" }\nview landscape\n')

    assert result.errors == ()
    assert [b.id for b in parse_svg(result.drawing("landscape").svg).boundaries()] == ["atm"]


SHOE_COMPANY = (
    'person customer "Customer"\n'
    'group "Shoe company" {\n'
    '  system shop "Online shop"\n'
    '  person agent "Support agent"\n'
    "%s"
    "}\n"
    'customer -> shop "Orders shoes using"\n'
)


def _landscape(compile_diagram, members):
    result = compile_diagram.execute(SHOE_COMPANY % members)
    assert result.errors == ()
    return parse_svg(result.drawing("landscape").svg)


@pytest.mark.parametrize("side", ["below", "above"])
def test_a_box_placed_against_a_person_leaves_the_sides_of_the_group(compile_diagram, side):
    before = _landscape(compile_diagram, "")
    after = _landscape(compile_diagram, f'  system desk "Support desk" {side} agent\n')

    def sides(doc):
        group = doc.boundary("Shoe company")
        return group.x, group.right, [doc.node(id).x for id in ("customer", "agent", "shop")]

    assert sides(after) == sides(before)


def test_a_group_that_starts_with_a_person_keeps_the_gap_of_the_row(compile_diagram):
    doc = _landscape(compile_diagram, "")

    assert doc.boundary("Shoe company").x - doc.node("customer").right == pytest.approx(180)

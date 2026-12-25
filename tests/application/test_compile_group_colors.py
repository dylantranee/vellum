"""In a landscape with groups, each group has a color for its people and one for its systems,
and each system outside has its own."""

import pytest

from tests.svgquery import parse_svg
from vellum.domain.model.values import COLOR_NAMES

NAMES = {hex: name for name, hex in COLOR_NAMES.items()}


@pytest.fixture
def colors(compile_diagram):
    def colors(source, key="landscape"):
        result = compile_diagram.execute(source)
        assert result.errors == ()
        [svg] = [d.svg for d in result.drawings if d.key == key]
        doc = parse_svg(svg)
        return {
            box.id: NAMES[next(e.get("stroke") for e in box.el if e.get("stroke"))]
            for box in (*doc.nodes(), *doc.boundaries())
        }

    return colors


def group(n, people=1, systems=1):
    members = [f'  person p{n}{i} "P"\n' for i in range(people)]
    members += [f'  system s{n}{i} "S"\n' for i in range(systems)]
    return f'group "G{n}" {{\n{"".join(members)}}}\n'


def test_people_and_systems_of_a_group_have_a_color_each_and_no_two_groups_share_one(colors):
    found = colors(group(1, 2, 2) + group(2, 2, 2) + group(3, 2, 2) + 'person u "U"\nview landscape\n')

    assert [found[id] for id in ("p10", "p11", "s10", "s11")] == ["teal", "teal", "blue", "blue"]
    assert [found[id] for id in ("p20", "p21", "s20", "s21")] == ["magenta"] * 2 + ["purple"] * 2
    assert [found[id] for id in ("p30", "p31", "s30", "s31")] == ["orange"] * 2 + ["red"] * 2
    assert found["u"] == "green"
    assert {found[g] for g in ("G1", "G2", "G3")} == {"grey"}


def test_the_fourth_group_starts_again(colors):
    found = colors("".join(group(n) for n in range(1, 5)) + "view landscape\n")

    assert (found["p40"], found["s40"]) == ("teal", "blue")


@pytest.mark.parametrize("groups, distinct", [(1, 6), (2, 4), (3, 2)])
def test_each_system_outside_has_its_own_color_until_they_run_out(colors, groups, distinct):
    def outside(count):
        systems = "".join(f'system o{i} "O"\n' for i in range(count))
        found = colors("".join(group(n) for n in range(1, groups + 1)) + systems + "view landscape\n")
        return found, [found[f"o{i}"] for i in range(count)]

    found, own = outside(distinct)
    inside = {found[f"{kind}{n}0"] for kind in "ps" for n in range(1, groups + 1)}
    assert len(set(own)) == distinct
    assert not set(own) & (inside | {"green"})
    assert set(outside(distinct + 1)[1]) == set(own)


def test_a_system_outside_keeps_the_color_of_its_other_views_when_it_is_free(colors):
    source = (
        'group "Shop" {\n  system shop "Shop"\n  system desk "Desk"\n  system stock "Stock"\n}\n'
        'system dhl "DHL"\nsystem stripe "Stripe"\n'
        'desk -> shop "a"\nshop -> stock "b"\nshop -> stripe "c"\nstock -> dhl "d"\n'
        "view landscape\nview context shop\n"
    )

    assert colors(source, "context-shop")["stripe"] == colors(source)["stripe"] == "purple"
    assert colors(source)["dhl"] == "orange"


def test_a_written_color_or_a_theme_wins_and_does_not_shift_the_others(colors):
    source = group(1) + 'system a "A"\nsystem b "B"\nview landscape\n'
    written = source.replace('system a "A"', 'system a "A" color=green').replace(
        'person p10 "P"', 'person p10 "P" color=red'
    )

    assert (colors(written)["a"], colors(written)["p10"]) == ("green", "red")
    assert colors(written)["b"] == colors(source)["b"]
    assert colors("theme person color=brown\n" + source)["p10"] == "brown"


def test_a_landscape_without_groups_and_the_other_views_stay_as_they_are(colors):
    plain = 'person u "U"\nsystem a "A"\nsystem b "B"\nu -> a "x"\na -> b "y"\nview landscape\n'
    grouped = 'group "G" {\n  person u "U"\n  system a "A"\n}\nsystem b "B"\nu -> a "x"\na -> b "y"\n'

    assert set(colors(plain).values()) == {"green", "blue"}
    assert colors(grouped + "view landscape\nview context a\n", "context-a") == {
        "u": "green", "a": "blue", "b": "orange",
    }

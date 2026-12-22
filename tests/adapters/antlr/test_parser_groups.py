import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.application.dto import SourceError
from vellum.domain.model.values import Name


def parse(source):
    return AntlrModelSourceParser().parse(source)


def errors(source):
    with pytest.raises(SourceError) as caught:
        parse(source)
    return [(e.line, e.col, e.message, e.suggestion) for e in caught.value.errors]


def test_a_group_holds_people_and_systems_with_their_containers():
    model = parse(
        'group "Big Bank" {\n  person clerk "Clerk"\n  system atm "ATM" {\n    container app "App"\n  }\n}\nperson b "B"\n'
    ).model

    assert model.groups == (Name("Big Bank"),)
    assert [p.group for p in model.persons] == [Name("Big Bank"), None]
    assert model.systems[0].group == Name("Big Bank")
    assert model.containers[0].system == model.systems[0].id


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('group "A" { }\ngroup "A" { }\n', [(2, 7, 'group "A" is already declared on line 1', None)]),
        ('group "" { }\n', [(1, 7, "the name is empty", None)]),
        ('group "A" {\n  container c "C"\n}\n', [(2, 3, "only people and systems can go inside a group", None)]),
        ('group "A" {\n  group "B" { }\n}\n', [(2, 3, "only people and systems can go inside a group", None)]),
        ('group "A" {\n  a -> b "x"\n}\n', [(2, 3, "only people and systems can go inside a group", None)]),
        ('group "A" {\n  persn p "P"\n}\n', [(2, 3, "unknown keyword 'persn'", "person")]),
        ('group "A" {\n  person p "P"\n', [(2, 15, "missing '}' to close group \"A\"", None)]),
        ('grup "A" {\n  person p "P"\n}\n', [(1, 1, "unknown keyword 'grup'", "group")]),
        ('group Bank {\n  person p "P"\n}\n', [(1, 7, 'expected a name in quotes, e.g. "Bank"', None)]),
        ('group "A"\nperson p "P"\n', [(1, 10, "expected '{' after \"A\"", None)]),
        ('group "A" color=#fff { person p "P" }\n', [(1, 11, "a group takes no attributes", None)]),
        ("group 'A' {\n}\n", [(1, 7, "names use double quotes", None)]),
        ('person group "G"\n', [(1, 8, "'group' is a keyword", None)]),
        ('person p "P"\ngroup "A" { }\np -> group "x"\n', [(3, 6, "'group' is a keyword", None)]),
    ],
)
def test_mistakes_with_groups(source, expected):
    assert errors(source) == expected


def test_a_mistake_in_a_groups_name_leaves_its_members_declared():
    found = errors('group "" {\n  person p "P"\n  system s "S"\n}\np -> s "Uses"\nview landscape\n')

    assert found == [(1, 7, "the name is empty", None)]


def test_a_group_without_its_opening_brace_is_one_error():
    assert errors('group "A"\n  person p "P"\n}\nview landscape\n') == [(1, 10, "expected '{' after \"A\"", None)]


def test_a_broken_line_in_a_group_is_one_error_and_the_rest_is_checked():
    found = errors('group "A" {\n  person p\n  system s "S" colour=#fff\n}\nq -> s "Uses"\n')

    assert [line for line, *_ in found] == [2]

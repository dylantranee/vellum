"""Model and layout errors use one pattern, "<what's wrong>; expected a, b or c",
in the language's own words (kind, side, element, arrow)."""

import pytest

PRELUDE = 'person a "A"\nperson b "B"\n'


@pytest.mark.xfail(strict=True, reason="red")
@pytest.mark.parametrize(
    "source, message",
    [
        ('person a "A"\nperson a "B"\n', "'a' is already declared on line 1"),
        ('person a "A"\nsystem s "S"\na -> s "uses"\n', "relate to a container of 's', not the system"),
        ('person a "A"\nsystem s "S"\ns -> a "uses"\n', "relate from a container of 's', not the system"),
        ('system s "S"\nperson a "A" below s\n', "place against a container of 's', not the system"),
        ('person a "A"\na -> a "x"\n', "'a' cannot relate to itself"),
        ('person a "A" below b\nperson b "B" below a\n', "placement cycle: b, a, b"),
        ('person a "A"\nperson b "B" below a above a\n', "'b' is already placed on the y axis"),
        ("theme persn color=#fff\n", "unknown kind 'persn'; expected person, container or system"),
        ('person a "A" tech="x"\n', "a person has no 'tech'; expected desc or color"),
        (f'{PRELUDE}a -> b "x" color=#fff\n', "a relationship has no 'color'; expected tech, from or to"),
        ('theme person desc="x"\n', "a theme has no 'desc'; expected color"),
        (
            'container c "C" shape=cylindr\n',
            "unknown shape 'cylindr'; expected box, terminal, browser or database",
        ),
        (f'{PRELUDE}a -> b "x" from=lft\n', "unknown side 'lft'; expected top, bottom, left or right"),
        (f'{PRELUDE}a -> b "x" to=lft\n', "unknown side 'lft'; expected top, bottom, left or right"),
        ('person a "A"\nperson b "B" x: below a\n', "'below' places on the y axis; use 'y:'"),
        (
            'system s "S" {\n container c "C" x: 0 y: 0\n container d "D" x: 600 y: 0\n}\n'
            'person p "P" x: 300 y: 0\n',
            "'p' overlaps system 's'",
        ),
    ],
)
def test_model_and_layout_errors_read_plainly(compile_diagram, source, message):
    assert compile_diagram.execute(source).errors[0].message == message


@pytest.mark.parametrize(
    "source, message",
    [
        ('person a "A" color=#12\n', "invalid color '#12'; expected #rgb or #rrggbb"),
        ('person a "A" desc="x" desc="y"\n', "duplicate attribute 'desc'"),
        (f"{PRELUDE}person c \"C\" right-of a gap=20000\n", "gap must be at most 10000"),
        ('person a "A" x: 0 y: 0\nperson b "B" x: 10 y: 10\n', "'b' overlaps 'a'"),
        ('person reader "R"\nperson b "B" below redaer\n', "unknown element 'redaer'"),
    ],
)
def test_messages_that_already_read_plainly_are_kept(compile_diagram, source, message):
    assert compile_diagram.execute(source).errors[0].message == message


@pytest.mark.xfail(strict=True, reason="red")
def test_a_misspelt_side_still_suggests_the_side(compile_diagram):
    [error] = compile_diagram.execute(f'{PRELUDE}a -> b "x" from=lft\n').errors

    assert (error.message, error.suggestion) == (
        "unknown side 'lft'; expected top, bottom, left or right",
        "left",
    )

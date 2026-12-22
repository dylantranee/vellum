"""Smoke test of the composition root: ``vellum build`` wired by ``vellum.bootstrap``
with the real adapters, on the MangaHub example."""

import re
from pathlib import Path

import pytest

from tests.svgquery import parse_svg
from vellum.bootstrap import main

EXAMPLE = Path(__file__).parents[1] / "examples" / "mangahub.c4"
NO_VIEWS = Path(__file__).parent / "fixtures" / "mangahub-no-views.c4"


def test_vd_build_writes_the_mangahub_svg(tmp_path):
    output = tmp_path / "mangahub.svg"

    status = main(["build", str(NO_VIEWS), "-o", str(output)])

    assert status == 0
    doc = parse_svg(output.read_text(encoding="utf-8"))
    assert len(doc.nodes()) == 9
    assert doc.boundary("mangahub").id == "mangahub"
    assert len(doc.edges()) == 8


def test_vd_build_reports_an_error_with_its_position_and_exits_1(tmp_path, capsys):
    source = tmp_path / "bad.c4"
    source.write_text('person a "A"\na -> b "uses"\n', encoding="utf-8")

    status = main(["build", str(source)])

    assert status == 1
    assert f"{source}:2:6: error: unknown element 'b'" in capsys.readouterr().err


def test_vd_check_names_the_line_of_a_suggested_element(tmp_path, capsys):
    source = tmp_path / "bad.c4"
    source.write_text('person reader "R"\nperson admin "A" below redaer\n', encoding="utf-8")

    status = main(["check", str(source)])

    assert status == 1
    # 'person admin "A" below ' is 23 characters: the reference is at column 24.
    assert capsys.readouterr().err.split("\n") == [
        f"{source}:2:24: error: unknown element 'redaer'",
        'person admin "A" below redaer',
        " " * 23 + "^^^^^^",
        "  did you mean 'reader' (line 1)?",
        f"{source}:1:8: note: used as 'redaer' on line 2",
        "",
    ]


def test_vd_check_blames_a_misspelt_declaration_and_notes_its_references(tmp_path, capsys):
    source = tmp_path / "catalo.c4"
    source.write_text(
        NO_VIEWS.read_text(encoding="utf-8").replace('container catalog "', 'container catalo "'),
        encoding="utf-8",
    )

    status = main(["check", str(source)])

    assert status == 1
    note = "note: declared as 'catalo' on line 21"
    assert capsys.readouterr().err.split("\n") == [
        f"{source}:21:13: error: 3 references use 'catalog', not 'catalo'",
        '  container catalo "Catalog service" tech="Go, gRPC" shape=terminal',
        " " * 12 + "^^^^^^",
        "  rename it 'catalog'",
        f"{source}:27:46: {note}",
        f"{source}:37:12: {note}",
        f"{source}:39:1: {note}",
        "",
    ]


def test_vd_check_exits_0_for_the_example_and_1_with_an_error(tmp_path, capsys):
    bad = tmp_path / "bad.c4"
    bad.write_text('person a "A"\na -> b "uses"\n', encoding="utf-8")

    assert main(["check", str(EXAMPLE)]) == 0
    assert main(["check", str(bad)]) == 1
    assert f"{bad}:2:6: error: unknown element 'b'" in capsys.readouterr().err


def test_the_example_ships_inside_the_package_so_a_non_editable_install_serves_it():
    from importlib.resources import files

    shipped = files("vellum").joinpath("examples", "mangahub.c4")

    assert shipped.read_text(encoding="utf-8") == EXAMPLE.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("package_path", "checkout_path"),
    [
        (("docs", "language.md"), ("docs", "language.md")),
        (("examples", "hero.c4"), ("examples", "hero.c4")),
        (("examples", "shop.c4"), ("examples", "shop.c4")),
        (("examples", "newsletter.c4"), ("examples", "newsletter.c4")),
        (("examples", "bad.c4"), ("examples", "bad.c4")),
    ],
)
def test_the_docs_and_landing_examples_ship_inside_the_package(package_path, checkout_path):
    from importlib.resources import files

    shipped = files("vellum").joinpath(*package_path)
    checkout = Path(__file__).parents[1].joinpath(*checkout_path)

    assert shipped.read_text(encoding="utf-8") == checkout.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "name",
    [
        ("templates", "base.html.j2"),
        ("templates", "landing.html.j2"),
        ("templates", "playground.html.j2"),
        ("templates", "docs.html.j2"),
        ("templates", "404.html.j2"),
        ("templates", "partials", "nav.html.j2"),
        ("templates", "partials", "vel.html.j2"),
        ("static", "500.html"),
    ],
)
def test_the_web_templates_and_500_page_ship_inside_the_package(name):
    from importlib.resources import files

    assert files("vellum.adapters.web").joinpath(*name).is_file()


def test_vd_check_prints_a_warning_at_its_relationship(tmp_path, capsys):
    source = tmp_path / "through.c4"
    source.write_text(
        'person a "A" x: 0 y: 0\nperson b "B" x: 300 y: 0\nperson c "C" x: 600 y: 0\na -> c "x"\n',
        encoding="utf-8",
    )

    assert main(["check", str(source)]) == 0
    assert capsys.readouterr().err.split("\n") == [
        f"{source}:4:1: warning: arrow a -> c crosses 'b'",
        'a -> c "x"',
        "^^^^^^",
        f"{source}:4:1: warning: label of a -> c overlaps 'b'",
        'a -> c "x"',
        "^^^^^^",
        "",
    ]


def test_the_readme_shows_the_real_error_for_bad_c4(monkeypatch, capsys):
    readme = (Path(__file__).parents[1] / "README.md").read_text(encoding="utf-8")
    shown = re.search(r"```\n(bad\.c4:.*?)```", readme, re.S).group(1)
    monkeypatch.chdir(EXAMPLE.parent)

    main(["check", "bad.c4"])

    assert capsys.readouterr().err == shown


@pytest.mark.parametrize("command", ["check", "build"])
def test_vd_reports_a_file_that_is_not_utf8_in_one_line_and_exits_2(command, tmp_path, capsys):
    source = tmp_path / "latin1.c4"
    source.write_bytes(b'person a "\xff"\n')

    status = main([command, str(source)])

    assert status == 2
    assert capsys.readouterr().err == f"vellum: cannot read {source}: not UTF-8 text\n"

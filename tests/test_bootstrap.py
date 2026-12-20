"""Smoke test of the composition root: ``vellum build`` wired by ``vellum.bootstrap``
with the real adapters, on the MangaHub example."""

from pathlib import Path

import pytest

from tests.svgquery import parse_svg
from vellum.bootstrap import main

EXAMPLE = Path(__file__).parents[1] / "examples" / "mangahub.c4"


def test_vd_build_writes_the_mangahub_svg(tmp_path):
    output = tmp_path / "mangahub.svg"

    status = main(["build", str(EXAMPLE), "-o", str(output)])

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

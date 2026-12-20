"""CompileDiagram wired with the real EstimatedTextLayout (via bootstrap)."""

import pytest

from tests.svgquery import parse_svg
from vd.bootstrap import build_compile_diagram

CJK = "日本語の説明文がとても長いですね。漫画を読むのが好きです。"


def _node(source: str, id: str):
    result = build_compile_diagram().execute(source)
    assert result.errors == ()
    return parse_svg(result.svg).node(id)


def test_a_description_without_spaces_wraps_between_cjk_characters():
    node = _node(f'container c "C" desc="{CJK}"', "c")

    lines = node.lines("desc")
    assert len(lines) > 1
    assert "".join(lines) == CJK


@pytest.mark.xfail(strict=True, reason="red: not implemented yet")
def test_full_width_characters_are_estimated_wider_than_latin_ones():
    latin = _node('container c "MMMMMMMMMMMM"', "c")
    cjk = _node('container c "漫画漫画漫画漫画漫画漫画"', "c")

    assert cjk.w > latin.w

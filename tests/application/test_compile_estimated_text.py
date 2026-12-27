import pytest

from tests.svgquery import parse_svg
from tests.whole import containers, in_system
from vellum.bootstrap import build_compile_diagram

CJK = "日本語の説明文がとても長いですね。漫画を読むのが好きです。"


def _node(source: str, id: str):
    contained = source.startswith("container")
    result = build_compile_diagram().execute(in_system(source) if contained else source)
    assert result.errors == ()
    return (containers(result) if contained else parse_svg(result.svg)).node(id)


def test_a_description_without_spaces_wraps_between_cjk_characters():
    node = _node(f'container c "C" desc="{CJK}"', "c")

    lines = node.lines("desc")
    assert len(lines) > 1
    assert "".join(lines) == CJK


def test_full_width_characters_are_estimated_wider_than_latin_ones():
    latin = _node('container c "MMMMMMMMMMMM"', "c")
    cjk = _node('container c "漫画漫画漫画漫画漫画漫画"', "c")

    assert cjk.w > latin.w


def test_a_bold_name_is_estimated_wider_than_plain_text_of_the_same_length():
    # 20 plain characters at the 20 px name size are 20 * 20 * 0.55 = 220, plus
    # 16 px padding each side = 252. Bold is heavier.
    node = _node('container c "abcdefghijklmnopqrst"', "c")

    assert node.w > 252

"""A container stands inside a system. These put the containers a test needs in one, and
read the drawing that shows them."""

from tests.svgquery import parse_svg

WHOLE = "whole"


def in_system(lines: str) -> str:
    return f'system {WHOLE} "Whole" {{\n{lines}\n}}\n'


def containers(result):
    return parse_svg(result.drawing(f"containers-{WHOLE}").svg)

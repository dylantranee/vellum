"""Snippets count lines as the parser does: only a newline ends one."""

import pytest

from vellum.application.snippets import snippet


@pytest.mark.xfail(strict=True, reason="red")
def test_a_line_separator_inside_a_string_does_not_start_a_new_line():
    source = 'person a "x\u2028y"\nperson b "B" right-of zz\n'

    assert snippet(source, 2, 23, 2) == 'person b "B" right-of zz\n' + " " * 22 + "^^"


@pytest.mark.xfail(strict=True, reason="red")
def test_a_form_feed_inside_a_string_does_not_start_a_new_line():
    source = 'person a "x\x0cy"\nperson b "B" right-of zz\n'

    assert snippet(source, 2, 23, 2) == 'person b "B" right-of zz\n' + " " * 22 + "^^"


def test_a_windows_line_ending_is_not_part_of_the_line():
    source = 'person a "A"\r\nperson b "B" right-of zz\r\n'

    assert snippet(source, 2, 23, 2) == 'person b "B" right-of zz\n' + " " * 22 + "^^"

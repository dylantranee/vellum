"""Shared fixtures. ``compile_diagram`` wires the real adapters around the
``CompileDiagram`` seam, with ``FixedWidthTextLayout`` for predictable sizing."""

from __future__ import annotations

import pytest

from tests.fakes import FixedWidthTextLayout


@pytest.fixture
def text_layout() -> FixedWidthTextLayout:
    return FixedWidthTextLayout(char_width=10.0)


@pytest.fixture
def compile_diagram(text_layout):
    from vellum.adapters.antlr.parser import AntlrModelSourceParser
    from vellum.adapters.svg.renderer import SvgSceneRenderer
    from vellum.application.compile_diagram import CompileDiagram

    return CompileDiagram(
        parser=AntlrModelSourceParser(),
        text_layout=text_layout,
        renderer=SvgSceneRenderer(),
    )

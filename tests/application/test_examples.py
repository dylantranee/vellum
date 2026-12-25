"""The example files draw without a warning, and need a view only for what has no other way."""

from pathlib import Path

import pytest

from vellum.adapters.antlr.parser import AntlrModelSourceParser
from vellum.adapters.svg.renderer import SvgSceneRenderer
from vellum.adapters.text.estimated import EstimatedTextLayout
from vellum.application.compile_diagram import CompileDiagram

EXAMPLES = Path(__file__).parents[2] / "examples"


@pytest.mark.parametrize(
    "name, drawings",
    [
        ("hero", ["context-mangahub", "containers-mangahub"]),
        ("mangahub", ["context-mangahub", "containers-mangahub", "components-backend"]),
        ("shop", ["landscape", "context-shop", "containers-shop", "components-orders"]),
        ("clinic", ["landscape", "context-booking", "containers-booking", "components-api"]),
    ],
)
def test_an_example_draws_without_a_warning(name, drawings):
    compile_diagram = CompileDiagram(AntlrModelSourceParser(), EstimatedTextLayout(), SvgSceneRenderer())
    source = (EXAMPLES / f"{name}.c4").read_text(encoding="utf-8")

    result = compile_diagram.execute(source)

    assert (result.errors, result.warnings) == ((), ())
    assert [d.key for d in result.drawings] == drawings
    assert not {"view containers", "view components"} & {" ".join(line.split()[:2]) for line in source.split("\n")}

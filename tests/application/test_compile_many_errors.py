"""A source with thousands of errors is reported in seconds: the work per error
does not grow with the size of the source."""

import time

import pytest

SOURCES = {
    "16,000 broken lines": "person a\n" * 16000,
    "16,000 unknown references": 'person a "A"\n' + 'a -> zz "x"\n' * 16000,
}


@pytest.mark.xfail(strict=True, reason="red")
@pytest.mark.parametrize("name", SOURCES)
def test_sixteen_thousand_errors_are_reported_within_five_seconds(compile_diagram, name):
    start = time.perf_counter()

    result = compile_diagram.execute(SOURCES[name])

    assert len(result.errors) == 16000
    assert time.perf_counter() - start < 5

import time

from vellum.application.compile_diagram import MAX_ARROWS

TOO_MANY = "this file draws {} arrows; the limit is 5000"


def joined_systems(count: int) -> str:
    """Every two of ``count`` systems joined by one arrow."""
    lines = [f'system s{i} "S{i}"' for i in range(count)]
    lines += [f's{i} -> s{j} "calls"' for i in range(count) for j in range(i + 1, count)]
    return "\n".join(lines) + "\n"


def arrows_to_one_container(count: int) -> str:
    lines = ['person p "P"', 'container api "API"']
    return "\n".join([*lines, *(f'p -> api "use {i}"' for i in range(count))]) + "\n"


def test_the_arrows_of_all_views_count_and_the_view_that_passes_the_limit_is_blamed(
    compile_diagram,
):
    source = joined_systems(60) + "view context s0\nview context s1\nview context s2\nview context s3\n"

    result = compile_diagram.execute(source)

    [error] = result.errors
    assert result.drawings == ()
    assert error.message == TOO_MANY.format(4 * 1770)
    assert error.hint == "split it into smaller files"
    line = source.splitlines()[error.line - 1]
    assert (line, line[error.col - 1 :][: error.length]) == ("view context s2", "s2")


def test_a_file_with_no_view_is_blamed_at_the_arrow_that_passes_the_limit(compile_diagram):
    result = compile_diagram.execute(arrows_to_one_container(MAX_ARROWS + 1))

    [error] = result.errors
    assert error.message == TOO_MANY.format(5001)
    assert (error.line, error.col) == (5003, 1)


def test_only_drawn_arrows_count(compile_diagram):
    source = 'system a "A"\nsystem b "B"\na -> b "calls"\n' + joined_systems(110)

    result = compile_diagram.execute(source + "view context a\n")

    assert result.errors == ()
    assert result.summary.relationships == 1


def test_a_file_far_over_the_limit_is_refused_quickly(compile_diagram):
    source = joined_systems(60) + "".join(f"view context s{i}\n" for i in range(50))

    start = time.perf_counter()
    result = compile_diagram.execute(source)

    assert result.errors[0].message == TOO_MANY.format(88500)
    assert time.perf_counter() - start < 5

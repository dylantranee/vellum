import time

from vellum.application.compile_diagram import MAX_ARROWS

TOO_MANY = "this file draws {} arrows; the limit is 5000"


def joined_systems(count: int, grouped: bool = False) -> str:
    lines = [f'system s{i} "S{i}"' for i in range(count)]
    if grouped:
        lines = ['group "G" {', *lines, "}"]
    lines += [f's{i} -> s{j} "calls"' for i in range(count) for j in range(i + 1, count)]
    return "\n".join(lines) + "\n"


def arrows_to_one_container(count: int) -> str:
    lines = ['person p "P"', 'container api "API"']
    return "\n".join([*lines, *(f'p -> api "use {i}"' for i in range(count))]) + "\n"


def test_the_arrows_of_all_drawings_count_and_the_arrow_that_passes_the_limit_is_blamed(
    compile_diagram,
):
    source = joined_systems(80, grouped=True)

    result = compile_diagram.execute(source)

    [error] = result.errors
    assert result.drawings == ()
    assert error.message == TOO_MANY.format(2 * 3160)
    assert error.hint == "split it into smaller files"
    arrows = [n for n, line in enumerate(source.splitlines(), 1) if "->" in line]
    assert (error.line, error.col) == (arrows[MAX_ARROWS - 3160], 1)


def test_a_file_with_no_view_is_blamed_at_the_arrow_that_passes_the_limit(compile_diagram):
    result = compile_diagram.execute(arrows_to_one_container(MAX_ARROWS + 1))

    [error] = result.errors
    assert error.message == TOO_MANY.format(5001)
    assert (error.line, error.col) == (5003, 1)


def test_a_file_far_over_the_limit_is_refused_quickly(compile_diagram):
    source = joined_systems(150)

    start = time.perf_counter()
    result = compile_diagram.execute(source)

    assert result.errors[0].message == TOO_MANY.format(11175)
    assert time.perf_counter() - start < 5

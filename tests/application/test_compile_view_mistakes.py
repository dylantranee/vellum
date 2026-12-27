import pytest

MODEL = (
    'person buyer "Buyer"\n'
    'system shop "Shop" {{\n'
    '  container web "Web"\n'
    '  container api "API" {{\n'
    '    component orders "Orders"\n{api}'
    "  }}\n{shop}"
    "}}\n"
    'system bank "Bank"\n'
    'system idle "Idle"\n'
    'buyer -> web "Buys on"\n'
    'web -> orders "Calls"\n'
    'orders -> bank "Pays with"\n'
)
SHOP = 6


def model(api: str = "", shop: str = "") -> str:
    return MODEL.format(api=api, shop=shop)


def _rows(items, first=0):
    return [(i.line - first, i.col, i.length, i.message) for i in items]


@pytest.fixture
def errors(compile_diagram):
    return lambda source, first=0: _rows(compile_diagram.execute(source).errors, first)


@pytest.fixture
def warnings(compile_diagram):
    def warnings(source: str, first: int = 0):
        result = compile_diagram.execute(source)
        assert result.errors == ()
        assert len(result.drawings) == 3
        return _rows(result.warnings, first)

    return warnings


def test_a_line_that_names_an_element_the_drawing_does_not_show(warnings):
    assert warnings(model(shop="  idle right-of buyer\n  web below orders\n"), SHOP) == [
        (1, 3, 4, "'idle' is not in the containers drawing of 'shop'; no arrow joins it to a container of 'shop'"),
        (2, 13, 6, "'orders' is not in the containers drawing of 'shop'"),
    ]


def test_a_skipped_line_leaves_the_others_and_the_other_drawings_as_they_are(compile_diagram):
    lines = "  web right-of buyer\n  api right-of web\n"
    good = compile_diagram.execute(model(shop=lines))
    odd = compile_diagram.execute(model(shop=f"{lines}  idle below web\n  bank below idle\n"))

    assert odd.drawings == good.drawings
    assert len(odd.warnings) == len(good.warnings) + 1


def test_a_placement_that_no_drawing_can_show_is_a_warning_at_its_target(compile_diagram):
    source = model().replace('"Web"', '"Web" below idle').replace('"Idle"', '"Idle" below buyer')
    result = compile_diagram.execute(source)

    assert result.errors == ()
    assert _rows(result.warnings) == [
        (3, 29, 4, "'web' is placed against 'idle', but no drawing shows both")
    ]


def test_a_placement_that_braces_replace_is_no_reason_to_warn(compile_diagram):
    source = model(shop="  web above api\n").replace('"Web"', '"Web" right-of buyer')

    result = compile_diagram.execute(source)

    assert (result.errors, result.warnings) == ((), ())


def test_mistakes_in_braces_wait_until_the_arrows_are_right(errors):
    source = model(shop="  idle below bank\n") + 'web -> oders "x"\n'

    assert errors(source, source.count("\n") - 1) == [(1, 8, 5, "unknown element 'oders'")]


def test_an_overlap_is_reported_at_the_line_that_places_the_box(errors):
    assert errors(model(shop="  buyer right-of web gap=40\n"), SHOP) == [
        (1, 3, 5, "'buyer' overlaps system 'shop'")
    ]


def test_an_overlap_with_what_no_line_of_the_drawing_places_is_reported_at_its_declaration(errors):
    [(line, col, length, message)] = errors(
        model(
            api="    web left-of orders gap=96\n    bank right-of orders gap=396\n",
            shop="  bank below web gap=94\n  buyer right-of web gap=196\n",
        )
    )
    assert (line, col, length) == (4, 13, 3)
    assert "which grew to hold 'api'" in message


def test_a_route_warning_names_its_view_and_points_at_the_relationship(warnings):
    crossing = "  web right-of buyer gap=720\n  api below web gap=264\n  bank right-of buyer gap=320\n"
    chosen = model(shop=crossing).replace('"Buys on"', '"Buys on" from=right to=left')

    [warning, *_] = warnings(chosen, chosen.count("\n") - 3)

    assert warning == (1, 1, 12, "arrow buyer -> web crosses 'bank' in view containers shop")


def test_a_route_warning_does_not_name_the_only_view(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\nperson b "B" right-of a gap=120\nperson c "C" right-of b gap=120\n'
        'a -> c "x" from=right to=left\n'
    )

    assert [w.message for w in result.warnings][0] == "arrow a -> c crosses 'b'"


def test_no_gap_warns_where_a_lifted_arrow_is_drawn(warnings):
    assert (1, 24, 1, "no room for the arrow web -> api") in warnings(
        model(shop="  api right-of web gap=0\n"), SHOP
    )


def test_no_gap_in_a_drawing_that_does_not_draw_the_arrow_is_fine(warnings):
    assert "no room" not in str(warnings(model(shop="  bank right-of buyer gap=0\n")))


def test_a_file_with_no_view_warns_about_no_gap_where_a_lifted_arrow_is_drawn(compile_diagram):
    result = compile_diagram.execute(
        'system s "S" {\n  container web "Web"\n  container api "API" right-of web gap=0 { component x "X" }\n}\n'
        'web -> x "Calls"\n'
    )

    assert (3, 40, 1, "no room for the arrow web -> api") in _rows(result.warnings)

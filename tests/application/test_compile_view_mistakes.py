import pytest

MODEL = (
    'person buyer "Buyer"\n'
    'system shop "Shop" {\n'
    '  container web "Web"\n'
    '  container api "API" {\n'
    '    component orders "Orders"\n'
    "  }\n"
    "}\n"
    'system bank "Bank"\n'
    'system idle "Idle"\n'
    'buyer -> web "Buys on"\n'
    'web -> orders "Calls"\n'
    'orders -> bank "Pays with"\n'
)
AT = MODEL.count("\n")


def _rows(items, first=AT):
    """Lines are counted from the first of the views."""
    return [(i.line - first, i.col, i.length, i.message) for i in items]


@pytest.fixture
def errors(compile_diagram):
    return lambda views: _rows(compile_diagram.execute(MODEL + views).errors)


@pytest.fixture
def warnings(compile_diagram):
    """Every view draws components, so the model itself has no warning."""

    def warnings(views: str, model: str = MODEL):
        result = compile_diagram.execute(model + "view components api { hide bank }\n" + views)
        assert result.errors == ()
        return _rows(result.warnings, model.count("\n") + 1)

    return warnings


@pytest.fixture
def skipped(compile_diagram):
    """The warnings of the view lines that name what their view does not draw."""

    def skipped(views: str):
        result = compile_diagram.execute(MODEL + views)
        assert result.errors == ()
        assert len(result.drawings) == 3
        return [row for row in _rows(result.warnings) if "this view" in row[3] or "is hidden" in row[3]]

    return skipped


def test_a_line_that_names_an_element_the_view_does_not_show(skipped):
    assert skipped(
        "view containers shop {\n"
        "  idle right-of buyer\n"
        "  web below orders\n"
        "  hide idle\n"
        "}\n"
        "view context shop {\n"
        "  hide idle\n"
        "  bank -> orders from=left\n"
        "}\n"
    ) == [
        (2, 3, 4, "'idle' is not in this view; no arrow joins it to a container of 'shop'"),
        (3, 13, 6, "'orders' is not in this view"),
        (7, 8, 4, "'idle' is not in this view; no arrow joins it to 'shop'"),
        (8, 11, 6, "'orders' is not in this view"),
    ]


def test_a_hidden_element_is_not_placed_and_the_line_that_places_it_is_blamed(skipped):
    assert skipped("view containers shop {\n  hide buyer\n  web right-of buyer\n}\n") == [
        (3, 16, 5, f"'buyer' is hidden on line {AT + 2}")
    ]


def test_a_line_above_its_hide_line_is_blamed_too(skipped):
    assert skipped("view containers shop {\n  web -> bank from=left\n  hide bank\n}\n") == [
        (2, 10, 4, f"'bank' is hidden on line {AT + 3}")
    ]


def test_an_element_the_view_would_not_show_anyway_is_not_called_hidden(skipped):
    assert skipped("view containers shop {\n  hide idle\n  web right-of idle\n}\n") == [
        (3, 16, 4, "'idle' is not in this view; no arrow joins it to a container of 'shop'")
    ]


def test_a_side_line_that_matches_no_arrow(skipped):
    assert skipped("view containers shop {\n  web -> buyer from=left\n}\n") == [
        (2, 3, 12, "no arrow web -> buyer in this view")
    ]


def test_a_skipped_line_leaves_the_others_and_the_other_drawings_as_they_are(compile_diagram):
    lines = "  web right-of buyer\n  api right-of web\n"
    good = compile_diagram.execute(MODEL + f"view containers shop {{\n{lines}}}\n")
    odd = compile_diagram.execute(
        MODEL + f"view containers shop {{\n{lines}  idle below web\n  bank below idle\n  buyer -> api from=top\n}}\n"
    )

    assert odd.drawings == good.drawings
    assert len(odd.warnings) == len(good.warnings) + 2


def test_an_unknown_name_in_a_view_is_still_an_error(errors):
    assert errors("view containers shop {\n  web right-of buyr\n}\n") == [(2, 16, 4, "unknown element 'buyr'")]


def test_a_placement_that_no_drawing_can_show_is_a_warning_at_its_target(compile_diagram):
    model = MODEL.replace('"Web"', '"Web" below idle').replace('"Idle"', '"Idle" below buyer')
    result = compile_diagram.execute(model)

    assert result.errors == ()
    assert _rows(result.warnings, 0) == [
        (3, 29, 4, "'web' is placed against 'idle', but no drawing shows both")
    ]


def test_a_placement_a_view_hides_or_replaces_is_no_reason_to_warn(compile_diagram):
    model = MODEL.replace('"Web"', '"Web" right-of buyer')

    for line in ("hide buyer", "web above bank"):
        result = compile_diagram.execute(model + f"view containers shop {{\n  {line}\n}}\n")
        assert "no drawing shows" not in str(result.warnings)


def test_mistakes_in_a_view_wait_until_the_arrows_are_right(errors):
    assert errors('web -> oders "x"\nview containers shop {\n  idle below bank\n}\n') == [
        (1, 8, 5, "unknown element 'oders'")
    ]


def test_boxes_that_overlap_are_reported_at_the_line_of_their_own_view(errors):
    assert errors(
        "view containers shop {\n  web right-of buyer\n}\n"
        "view context shop {\n  bank align-left shop  align-top shop\n}\n"
    ) == [(5, 3, 4, "'bank' overlaps 'shop'")]


def test_an_overlap_with_no_line_in_the_view_is_reported_at_its_scope(errors):
    assert errors("view containers shop {\n  buyer right-of web gap=40\n}\n") == [
        (2, 3, 5, "'buyer' overlaps system 'shop'")
    ]
    [(line, col, length, message)] = errors(
        "view components api {\n  web left-of orders gap=96\n  bank right-of orders gap=396\n}\n"
        "view containers shop {\n  bank below web gap=94\n  buyer right-of web gap=196\n}\n"
    )
    assert (line, col, length) == (5, 17, 4)
    assert "which grew to hold 'api'" in message


def test_a_route_warning_names_its_view_and_points_at_the_relationship(warnings):
    crossing = (
        "view containers shop {\n"
        "  web right-of buyer gap=720\n  api below web gap=264\n  bank right-of buyer gap=320\n}\n"
    )

    chosen = MODEL.replace('"Buys on"', '"Buys on" from=right to=left')
    [warning, *_] = warnings(crossing, chosen)

    assert warning == (-3, 1, 12, "arrow buyer -> web crosses 'bank' in view containers shop")


def test_a_route_warning_points_at_the_side_line_when_there_is_one(warnings):
    found = warnings(
        "view containers shop {\n"
        "  web right-of buyer gap=720\n  api below web gap=264\n  bank right-of buyer gap=320\n"
        "  buyer -> web from=right to=left\n}\n"
    )

    assert (5, 3, 12, "arrow buyer -> web crosses 'bank' in view containers shop") in found


def test_a_route_warning_does_not_name_the_only_view(compile_diagram):
    result = compile_diagram.execute(
        'person a "A"\nperson b "B"\nperson c "C"\na -> c "x" from=right to=left\n'
        "view landscape {\n  b right-of a gap=120\n  c right-of b gap=120\n}\n"
    )

    assert [w.message for w in result.warnings][0] == "arrow a -> c crosses 'b'"


def test_a_view_of_something_empty_warns_at_its_scope(warnings):
    assert warnings("view containers idle\nview components web\n") == [
        (1, 17, 4, "'idle' has no containers"),
        (2, 17, 3, "'web' has no components"),
    ]


def test_no_gap_warns_where_a_lifted_arrow_is_drawn(warnings):
    assert (2, 24, 1, "no room for the arrow web -> api") in warnings(
        "view containers shop {\n  api right-of web gap=0\n}\n"
    )


def test_no_gap_in_a_view_that_does_not_draw_the_arrow_is_fine(warnings):
    assert "no room" not in str(
        warnings("view landscape {\n  bank right-of idle gap=0\n}\n")
    )


def test_a_file_with_no_view_warns_about_no_gap_where_a_lifted_arrow_is_drawn(compile_diagram):
    result = compile_diagram.execute(
        'container web "Web"\ncontainer api "API" right-of web gap=0 { component x "X" }\n'
        'web -> x "Calls"\n'
    )

    assert (2, 38, 1, "no room for the arrow web -> api") in _rows(result.warnings, 0)

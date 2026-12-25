import pytest

from vellum.bootstrap import main

SHOP = (
    'person buyer "Buyer"\nsystem shop "Shop" {\n  container web "Web"\n}\n'
    'buyer -> web "Buys on"\n'
)
VIEWS = "view context shop\nview containers shop\n"


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "shop.c4"
    path.write_text(SHOP + VIEWS, encoding="utf-8")
    return path


def test_a_directory_gets_one_file_per_drawing(source, tmp_path):
    out = tmp_path / "new" / "out"

    assert main(["build", str(source), "-o", str(out)]) == 0

    assert sorted(p.name for p in out.iterdir()) == [
        "shop-containers-shop.svg",
        "shop-context-shop.svg",
    ]
    assert 'data-id="web"' in (out / "shop-containers-shop.svg").read_text(encoding="utf-8")


def test_view_picks_one_drawing_for_a_file_or_stdout(source, tmp_path, capsys):
    one = tmp_path / "one.svg"

    assert main(["build", str(source), "--view", "context-shop", "-o", str(one)]) == 0
    assert main(["build", str(source), "--view", "context-shop"]) == 0

    svg = one.read_text(encoding="utf-8")
    assert 'data-id="shop"' in svg and 'data-id="web"' not in svg
    assert capsys.readouterr().out == svg


@pytest.mark.parametrize("output", [[], ["-o", "one.svg"]], ids=["stdout", "file"])
def test_several_drawings_and_nowhere_to_put_them_all_lists_the_views(
    source, tmp_path, monkeypatch, capsys, output
):
    monkeypatch.chdir(tmp_path)

    assert main(["build", str(source), *output]) == 2

    out, err = capsys.readouterr()
    assert out == ""
    assert err.split("\n") == [
        f"vellum: {source} has 2 views; pick one with --view, or write them all with -o DIR",
        "  context-shop",
        "  containers-shop",
        "",
    ]
    assert not (tmp_path / "one.svg").exists()


def test_a_view_the_file_does_not_have_lists_the_ones_it_has(source, capsys):
    assert main(["build", str(source), "--view", "landscape"]) == 2

    assert capsys.readouterr().err.split("\n") == [
        f"vellum: {source} has no view 'landscape'",
        "  context-shop",
        "  containers-shop",
        "",
    ]


def test_views_whose_files_differ_only_in_case_are_not_written(tmp_path, capsys):
    source = tmp_path / "a.c4"
    source.write_text(
        'system shop "A"\nsystem Shop "B"\nview context shop\nview context Shop\n', encoding="utf-8"
    )
    out = tmp_path / "out"

    assert main(["build", str(source), "-o", str(out)]) == 2

    assert capsys.readouterr().err == (
        "vellum: context-shop and context-Shop differ only in case; pick one with --view\n"
    )
    assert not out.exists()


def test_a_directory_that_cannot_be_made_is_one_line_and_exits_2(source, tmp_path, capsys):
    taken = tmp_path / "taken"
    taken.write_text("", encoding="utf-8")

    assert main(["build", str(source), "-o", str(taken / "out")]) == 2

    assert capsys.readouterr().err.startswith(f"vellum: cannot write {taken / 'out'}: ")


def test_a_file_with_one_drawing_is_written_to_a_file(tmp_path):
    source = tmp_path / "one.c4"
    source.write_text('system shop "Shop"\nview context shop\n', encoding="utf-8")
    output = tmp_path / "one.svg"

    assert main(["build", str(source), "-o", str(output)]) == 0

    assert output.read_text(encoding="utf-8").startswith("<svg")


@pytest.mark.parametrize(
    "views, pick",
    [("", ["--view", "containers-shop"]), ("view context shop\n", ["--view", "context-shop"]), (VIEWS, ["--view", "context-shop"])],
    ids=["no view", "one view", "picked"],
)
def test_one_drawing_that_cannot_be_written_exits_2_and_says_why(tmp_path, capsys, views, pick):
    source = tmp_path / "shop.c4"
    source.write_text(SHOP + views, encoding="utf-8")
    directory = tmp_path / "out"
    directory.mkdir()

    for output, reason in [
        (directory, "Is a directory"),
        (tmp_path / "missing" / "x.svg", "No such file or directory"),
    ]:
        assert main(["build", str(source), *pick, "-o", str(output)]) == 2
        assert capsys.readouterr().err.endswith(f"vellum: cannot write {output}: {reason}\n")


@pytest.mark.parametrize("name", ["shop.png", "shop.PDF"])
def test_an_image_format_other_than_svg_is_refused(source, tmp_path, capsys, name):
    source.write_text(SHOP, encoding="utf-8")
    out = tmp_path / name

    assert main(["build", str(source), "-o", str(out)]) == 2

    assert not out.exists()
    assert capsys.readouterr().err == (
        f"vellum: cannot write {out}: build only draws SVG; try -o {tmp_path / 'shop.svg'}\n"
    )


def test_a_directory_named_like_an_image_still_gets_the_drawings(source, tmp_path):
    out = tmp_path / "shop.png"
    out.mkdir()

    assert main(["build", str(source), "-o", str(out)]) == 0
    assert len(list(out.iterdir())) == 2

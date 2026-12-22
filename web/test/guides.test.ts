// Indent guides: one line every two spaces of a line's indentation.
import { test } from "node:test";
import assert from "node:assert/strict";
import { blockLines, guideCounts } from "../src/core/guides.ts";

test("a line gets one guide per two spaces before its text", () => {
  assert.deepEqual(guideCounts(["a", " a", "  a", "   a", "      a"]), [0, 0, 1, 1, 3]);
});

test("a tab counts as the tab width", () => {
  assert.deepEqual(guideCounts(["\ta"], 4), [2]);
});

test("a blank line keeps the guides its neighbours share", () => {
  assert.deepEqual(guideCounts(["    a", "", "  ", "  b", "", "c"]), [2, 1, 1, 1, 0, 0]);
});

test("blank lines at the end get no guides", () => {
  assert.deepEqual(guideCounts(["  a", "", ""]), [1, 0, 0]);
});

test("only lines inside a block get guides", () => {
  const lines = ["system s {", "  container a", "      desc", "", "}", "a -> b", "      tech"];
  const inside = [false, true, true, true, false, false, false];
  assert.deepEqual(guideCounts(lines, 4, inside), [0, 1, 3, 1, 0, 0, 0]);
});

test("lines between a block's braces are inside it, and its first line opens it", { todo: "red" }, () => {
  const source = "system s {\n  container a\n\n}\na -> b";
  const found = [{ open: source.indexOf("{"), close: source.indexOf("}") }];
  assert.deepEqual(blockLines(source, found), {
    inside: [false, true, true, false, false],
    opens: [true, false, false, false, false],
  });
});

test("a block closed on its own line opens nothing", { todo: "red" }, () => {
  const source = "a { }\nb";
  assert.deepEqual(blockLines(source, [{ open: 2, close: 4 }]), { inside: [false, false], opens: [false, false] });
});

test("a nested block opens on its own line inside the outer one", { todo: "red" }, () => {
  const source = "a {\n  b {\n    c\n  }\n}";
  const found = [
    { open: source.indexOf("{", 4), close: source.indexOf("}") },
    { open: source.indexOf("{"), close: source.lastIndexOf("}") },
  ];
  assert.deepEqual(blockLines(source, found), {
    inside: [false, true, true, true, false],
    opens: [true, true, false, false, false],
  });
});

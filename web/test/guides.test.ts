// Indent guides: one line every two spaces of a line's indentation.
import { test } from "node:test";
import assert from "node:assert/strict";
import { guideCounts } from "../src/core/guides.ts";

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

test("only lines inside a block get guides", { todo: "red" }, () => {
  const lines = ["system s {", "  container a", "      desc", "", "}", "a -> b", "      tech"];
  const inside = [false, true, true, true, false, false, false];
  assert.deepEqual(guideCounts(lines, 4, inside), [0, 1, 3, 1, 0, 0, 0]);
});

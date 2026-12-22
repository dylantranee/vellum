// Indent guides: one line every two spaces of a line's indentation.
import { test } from "node:test";
import assert from "node:assert/strict";
import { guideCounts } from "../src/core/guides.ts";

test("a line gets one guide per two spaces before its text", { todo: "red" }, () => {
  assert.deepEqual(guideCounts(["a", " a", "  a", "   a", "      a"]), [0, 0, 1, 1, 3]);
});

test("a tab counts as the tab width", { todo: "red" }, () => {
  assert.deepEqual(guideCounts(["\ta"], 4), [2]);
});

test("a blank line keeps the guides its neighbours share", { todo: "red" }, () => {
  assert.deepEqual(guideCounts(["    a", "", "  ", "  b", "", "c"]), [2, 1, 1, 1, 0, 0]);
});

test("blank lines at the end get no guides", { todo: "red" }, () => {
  assert.deepEqual(guideCounts(["  a", "", ""]), [1, 0, 0]);
});

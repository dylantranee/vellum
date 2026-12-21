// The status bar at the foot of the editor card: "Ln 12, Col 18", 1-based, with
// columns counted in characters the way the compiler counts them.
import { test } from "node:test";
import assert from "node:assert/strict";
import { cursorLabel } from "../src/core/cursor.ts";

test("the start of the document is Ln 1, Col 1", { todo: "red" }, () => {
  assert.equal(cursorLabel(1, "person a", 0), "Ln 1, Col 1");
});

test("line 12 after 17 characters is Col 18", { todo: "red" }, () => {
  assert.equal(cursorLabel(12, "      right-of reader gap=230", 17), "Ln 12, Col 18");
});

test("an emoji counts as one character, as the compiler counts it", { todo: "red" }, () => {
  // '"😀 A' is 5 code points but 6 UTF-16 units.
  assert.equal(cursorLabel(3, '"😀 A"', 6), "Ln 3, Col 6");
});

// The server counts columns in code points; the editor counts UTF-16 units, so
// a character outside the Basic Multilingual Plane (an emoji) takes two.
import { test } from "node:test";
import assert from "node:assert/strict";
import { errorSpan, utf16Offset } from "../src/core/columns.ts";

test("a column before any emoji is the same offset", { todo: "red" }, () => {
  assert.equal(utf16Offset('person a "A" colr=#fff', 14), 13);
});

test("an emoji before the column shifts it by one unit", { todo: "red" }, () => {
  // 'person a "😀 A" ' is 15 code points: 'colr' is column 16, 16 units in.
  assert.equal(utf16Offset('person a "😀 A" colr=#fff', 16), 16);
});

test("a column past the end of the line stops at the end", { todo: "red" }, () => {
  assert.equal(utf16Offset("ab", 10), 2);
});

test("an error spans exactly its token's length", { todo: "red" }, () => {
  assert.deepEqual(errorSpan('person a "A" colr=#fff', 14, 4), { start: 13, end: 17 });
});

test("an emoji inside the span counts as one of its characters", { todo: "red" }, () => {
  // '😀x' at column 3 of 'a "😀x"' is two code points and three units.
  assert.deepEqual(errorSpan('a "😀x"', 3, 2), { start: 2, end: 5 });
});

test("without a length the span runs to the next space", { todo: "red" }, () => {
  assert.deepEqual(errorSpan('person a "A" colr=#fff', 14, null), { start: 13, end: 22 });
});

test("a span just past the end of the line marks the character before it", { todo: "red" }, () => {
  assert.deepEqual(errorSpan("person a", 9, 1), { start: 7, end: 8 });
});

// The server counts columns in code points; the editor counts UTF-16 units, so
// a character outside the Basic Multilingual Plane (an emoji) takes two.
import { test } from "node:test";
import assert from "node:assert/strict";
import { errorSpan, utf16Offset } from "../src/core/columns.ts";

test("a column before any emoji is the same offset", () => {
  assert.equal(utf16Offset('person a "A" colr=#fff', 14), 13);
});

test("an emoji before the column shifts it by one unit", () => {
  // 'person a "😀 A" ' is 15 code points: 'colr' is column 16, 16 units in.
  assert.equal(utf16Offset('person a "😀 A" colr=#fff', 16), 16);
});

test("a column past the end of the line stops at the end", () => {
  assert.equal(utf16Offset("ab", 10), 2);
});

test("an error spans exactly its token's length", () => {
  assert.deepEqual(errorSpan('person a "A" colr=#fff', 14, 4), { start: 13, end: 17 });
});

test("an emoji inside the span counts as one of its characters", () => {
  // '😀x' at column 3 of 'a "😀x"' is two code points and three units.
  assert.deepEqual(errorSpan('a "😀x"', 3, 2), { start: 2, end: 5 });
});

test("without a length the span runs to the next space", () => {
  assert.deepEqual(errorSpan('person a "A" colr=#fff', 14, null), { start: 13, end: 22 });
});

test("a span just past the end of the line marks the character before it", () => {
  assert.deepEqual(errorSpan("person a", 9, 1), { start: 7, end: 8 });
});

test("a note spans the reference it is on", () => {
  // Line 27 of mangahub.c4 with 'catalo' declared: the note on 'catalog' is at 27:46, 7 long.
  const line = '      desc="Stores the manga catalog." below catalog gap=80';
  assert.deepEqual(errorSpan(line, 46, 7), { start: 45, end: 52 });
});

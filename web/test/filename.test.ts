// The file tab: only the stem before ".c4" is renamed; ".c4" stays.
import { test } from "node:test";
import assert from "node:assert/strict";
import { fileStem, renamed } from "../src/core/filename.ts";

test("the stem is the name before .c4", () => {
  assert.equal(fileStem("mangahub.c4"), "mangahub");
});

test("a name without .c4 is all stem", () => {
  assert.equal(fileStem("notes"), "notes");
});

test("a new stem keeps .c4", () => {
  assert.equal(renamed("mangahub.c4", "shop"), "shop.c4");
});

test("spaces around the typed stem are dropped", () => {
  assert.equal(renamed("mangahub.c4", "  shop "), "shop.c4");
});

test("typing .c4 as well does not double it", () => {
  assert.equal(renamed("mangahub.c4", "shop.c4"), "shop.c4");
});

test("an empty stem reverts", () => {
  assert.equal(renamed("mangahub.c4", "   "), "mangahub.c4");
});

test("a slash, a backslash or another character files cannot hold reverts", () => {
  for (const bad of ["a/b", "a\\b", "a:b", "a*b", "a?b", 'a"b', "a<b", "a>b", "a|b", "..", "."]) {
    assert.equal(renamed("mangahub.c4", bad), "mangahub.c4", bad);
  }
});

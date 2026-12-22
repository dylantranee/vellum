// Which section the docs contents mark (docs/design.md, "Docs").
import { test } from "node:test";
import assert from "node:assert/strict";
import { currentSection } from "../src/core/section.ts";

const at = (tops: number[], more = {}) => currentSection({ tops, line: 300, atEnd: false, chosen: null, ...more });

test("the last heading past the line is current, or the first above them all", () => {
  assert.equal(at([-500, 200, 700]), 1);
  assert.equal(at([400, 900]), 0);
});

test("at the foot of the page it is the last one", () => {
  assert.equal(at([-500, 200, 700], { atEnd: true }), 2);
});

test("a chosen section stays current where the page cannot scroll to it", () => {
  assert.equal(at([-500, 200, 700], { atEnd: true, chosen: 1 }), 1);
});

test("a page without sections has none", () => {
  assert.equal(at([]), -1);
});

// The header row above the problem list (docs/design.md, "Playground", Error):
// a count, and a toggle that collapses the list from two problems. Expected
// values come from design.md.
import { test } from "node:test";
import assert from "node:assert/strict";
import { countLabel, problemPosition, problemsHead, problemsLabel, stillCollapsed } from "../src/core/problems.ts";

test("the header counts the problems in words", () => {
  assert.equal(problemsLabel(1), "1 problem");
  assert.equal(problemsLabel(2), "2 problems");
  assert.equal(problemsLabel(100), "100 problems");
});

test("without errors there is no header", () => {
  assert.equal(problemsHead({ count: 0, collapsed: false }), "none");
  assert.equal(problemsHead({ count: 0, collapsed: true }), "none");
});

test("one problem gets a plain header, with nothing to collapse", () => {
  assert.equal(problemsHead({ count: 1, collapsed: false }), "plain");
  assert.equal(problemsHead({ count: 1, collapsed: true }), "plain");
});

test("two problems or more get a toggle, open until the user collapses it", () => {
  assert.equal(problemsHead({ count: 2, collapsed: false }), "expanded");
  assert.equal(problemsHead({ count: 2, collapsed: true }), "collapsed");
  assert.equal(problemsHead({ count: 100, collapsed: true }), "collapsed");
});

test("the header counts the warnings of a source without errors", () => {
  assert.equal(countLabel({ errors: 0, warnings: 1 }), "1 warning");
  assert.equal(countLabel({ errors: 0, warnings: 6 }), "6 warnings");
  assert.equal(countLabel({ errors: 2, warnings: 0 }), "2 problems");
  assert.equal(countLabel({ errors: 0, warnings: 0 }), "");
});

const OPEN = { errors: false, warnings: false };

test("a collapse lasts while errors remain and ends when they are gone", () => {
  const collapsed = { errors: true, warnings: false };
  assert.deepEqual(stillCollapsed(collapsed, { errors: 4, warnings: 0 }), collapsed);
  assert.deepEqual(stillCollapsed(collapsed, { errors: 0, warnings: 0 }), OPEN);
  assert.deepEqual(stillCollapsed(collapsed, { errors: 0, warnings: 3 }), OPEN);
  assert.deepEqual(stillCollapsed(OPEN, { errors: 100, warnings: 0 }), OPEN);
});

test("collapsed warnings stay so through a mistake and end when they are gone", () => {
  const collapsed = { errors: false, warnings: true };
  assert.deepEqual(stillCollapsed(collapsed, { errors: 0, warnings: 2 }), collapsed);
  assert.deepEqual(stillCollapsed(collapsed, { errors: 1, warnings: 0 }), collapsed);
  assert.deepEqual(stillCollapsed(collapsed, { errors: 0, warnings: 0 }), OPEN);
});

test("a problem row shows its line and column", () => {
  assert.equal(problemPosition(12, 18), "12:18");
});

test("a problem without a place in the source shows no position", () => {
  assert.equal(problemPosition(0, 0), "");
});

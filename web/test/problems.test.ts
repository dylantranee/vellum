// The header row above the problem list (docs/design.md, "Playground", Error):
// a count, and a toggle that collapses the list once it overflows. Expected
// values come from design.md.
import { test } from "node:test";
import assert from "node:assert/strict";
import { problemsHead, problemsLabel, stillCollapsed } from "../src/core/problems.ts";

test("the header counts the problems in words", { todo: "red" }, () => {
  assert.equal(problemsLabel(1), "1 problem");
  assert.equal(problemsLabel(2), "2 problems");
  assert.equal(problemsLabel(100), "100 problems");
});

test("without errors there is no header", { todo: "red" }, () => {
  assert.equal(problemsHead({ count: 0, overflows: false, collapsed: false }), "none");
  assert.equal(problemsHead({ count: 0, overflows: true, collapsed: true }), "none");
});

test("problems that fit get a plain header, with nothing to collapse", { todo: "red" }, () => {
  assert.equal(problemsHead({ count: 1, overflows: false, collapsed: false }), "plain");
  assert.equal(problemsHead({ count: 3, overflows: false, collapsed: true }), "plain");
});

test("a list that overflows gets a toggle, open until the user collapses it", { todo: "red" }, () => {
  assert.equal(problemsHead({ count: 100, overflows: true, collapsed: false }), "expanded");
  assert.equal(problemsHead({ count: 100, overflows: true, collapsed: true }), "collapsed");
});

test("a collapse lasts while errors remain and ends when they are gone", { todo: "red" }, () => {
  assert.equal(stillCollapsed(true, 100), true);
  assert.equal(stillCollapsed(true, 4), true);
  assert.equal(stillCollapsed(true, 0), false);
  assert.equal(stillCollapsed(false, 100), false);
});

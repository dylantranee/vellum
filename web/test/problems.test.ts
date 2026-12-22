// The header row above the problem list (docs/design.md, "Playground", Error):
// a count, and a toggle that collapses the list from two problems. Expected
// values come from design.md.
import { test } from "node:test";
import assert from "node:assert/strict";
import { problemsHead, problemsLabel, stillCollapsed } from "../src/core/problems.ts";

test("the header counts the problems in words", () => {
  assert.equal(problemsLabel(1), "1 problem");
  assert.equal(problemsLabel(2), "2 problems");
  assert.equal(problemsLabel(100), "100 problems");
});

test("without errors there is no header", () => {
  assert.equal(problemsHead({ count: 0, collapsed: false }), "none");
  assert.equal(problemsHead({ count: 0, collapsed: true }), "none");
});

test("one problem gets a plain header, with nothing to collapse", { todo: "red" }, () => {
  assert.equal(problemsHead({ count: 1, collapsed: false }), "plain");
  assert.equal(problemsHead({ count: 1, collapsed: true }), "plain");
});

test("two problems or more get a toggle, open until the user collapses it", { todo: "red" }, () => {
  assert.equal(problemsHead({ count: 2, collapsed: false }), "expanded");
  assert.equal(problemsHead({ count: 2, collapsed: true }), "collapsed");
  assert.equal(problemsHead({ count: 100, collapsed: true }), "collapsed");
});

test("a collapse lasts while errors remain and ends when they are gone", () => {
  assert.equal(stillCollapsed(true, 100), true);
  assert.equal(stillCollapsed(true, 4), true);
  assert.equal(stillCollapsed(true, 0), false);
  assert.equal(stillCollapsed(false, 100), false);
});

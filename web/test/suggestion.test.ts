// The "did you mean" hint, worded as the CLI prints it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { didYouMean, problemLines } from "../src/core/suggestion.ts";

test("a suggested element names the line it is declared on", () => {
  assert.equal(didYouMean("catalo", 21), "did you mean 'catalo' (line 21)?");
});

test("a suggestion without a line is the name alone", () => {
  assert.equal(didYouMean("color", null), "did you mean 'color'?");
  assert.equal(didYouMean("color", undefined), "did you mean 'color'?");
});

// The problem row and the editor tooltip show the same lines.
test("a problem with a suggestion is its message, then the hint on its own line", { todo: "red" }, () => {
  assert.deepEqual(problemLines("unknown element 'redaer'", "reader", 1), [
    "unknown element 'redaer'",
    "did you mean 'reader' (line 1)?",
  ]);
});

test("a problem without a suggestion is its message alone", { todo: "red" }, () => {
  assert.deepEqual(problemLines("expected a description in quotes", null), [
    "expected a description in quotes",
  ]);
});

// The "did you mean" hint, worded as the CLI prints it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { didYouMean } from "../src/core/suggestion.ts";

test("a suggested element names the line it is declared on", { todo: "red" }, () => {
  assert.equal(didYouMean("catalo", 21), "did you mean 'catalo' (line 21)?");
});

test("a suggestion without a line is the name alone", { todo: "red" }, () => {
  assert.equal(didYouMean("color", null), "did you mean 'color'?");
  assert.equal(didYouMean("color", undefined), "did you mean 'color'?");
});

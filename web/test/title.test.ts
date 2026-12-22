import { test } from "node:test";
import assert from "node:assert/strict";
import { playgroundTitle } from "../src/core/title.ts";

test("the open file's name comes before the page title", () => {
  assert.equal(playgroundTitle("mangahub.c4"), "mangahub.c4 - Playground - Vellum");
});

test("without a file name the title is the page's own", () => {
  assert.equal(playgroundTitle(""), "Playground - Vellum");
  assert.equal(playgroundTitle(null), "Playground - Vellum");
});

// Tab titles put the page name first, so tabs stay apart when cut short
// (docs/design.md, "Pages"); the playground prepends the open file's name.
import { test } from "node:test";
import assert from "node:assert/strict";
import { playgroundTitle } from "../src/core/title.ts";

test("the open file's name comes before the page title", { todo: "red" }, () => {
  assert.equal(playgroundTitle("mangahub.c4"), "mangahub.c4 - Playground - Vellum");
});

test("without a file name the title is the page's own", { todo: "red" }, () => {
  assert.equal(playgroundTitle(""), "Playground - Vellum");
  assert.equal(playgroundTitle(null), "Playground - Vellum");
});

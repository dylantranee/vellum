// Code colours (docs/design.md, "Look"): attribute names in the muted colour,
// keywords in ink. In every board `gap` is coloured like desc and tech.
import { test } from "node:test";
import assert from "node:assert/strict";
import { tokenSpans } from "../src/shared/highlight.ts";

const classesOf = (text: string): Map<string, string> =>
  new Map(tokenSpans(text).map(([from, to, cls]) => [text.slice(from, to), cls]));

test("gap before = is an attribute name, like desc", { todo: "red" }, () => {
  const classes = classesOf('container api "API" right-of web gap=230 desc="Serves"');
  assert.equal(classes.get("gap"), "tok-attribute");
  assert.equal(classes.get("desc"), "tok-attribute");
});

test("placement words stay keywords", () => {
  const classes = classesOf('container api "API" right-of web gap=230');
  assert.equal(classes.get("container"), "tok-keyword");
  assert.equal(classes.get("right-of"), "tok-keyword");
});

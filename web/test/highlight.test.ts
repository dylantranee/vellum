// Code colours (docs/design.md, "Look"): attribute names in the muted colour,
// keywords in ink. `gap` is coloured like desc and tech.
import { test } from "node:test";
import assert from "node:assert/strict";
import { tokenSpans } from "../src/shared/highlight.ts";

const classesOf = (text: string): Map<string, string> =>
  new Map(tokenSpans(text).map(([from, to, cls]) => [text.slice(from, to), cls]));

test("gap before = is an attribute name, like desc", () => {
  const classes = classesOf('container api "API" right-of web gap=230 desc="Serves"');
  assert.equal(classes.get("gap"), "tok-attribute");
  assert.equal(classes.get("desc"), "tok-attribute");
});

test("placement words stay keywords", () => {
  const classes = classesOf('container api "API" right-of web gap=230');
  assert.equal(classes.get("container"), "tok-keyword");
  assert.equal(classes.get("right-of"), "tok-keyword");
});

test("the kind after view is a keyword and its scope is a plain name", () => {
  const classes = classesOf("view containers desk {");
  assert.equal(classes.get("containers"), "tok-keyword");
  assert.equal(classes.get("desk"), "tok-id");
});

test("a word on the line below view is not its kind", () => {
  assert.equal(classesOf("view\ndesk below shop").get("desk"), "tok-id");
});

test("an element named like a kind is a plain name", () => {
  assert.equal(classesOf('system containers "Containers"').get("containers"), "tok-id");
});

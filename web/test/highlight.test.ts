// Code colours (docs/design.md, "Look"): attribute names in the muted colour,
// keywords in ink. `gap` is coloured like desc and tech.
import { test } from "node:test";
import assert from "node:assert/strict";
import { tokenSpans } from "../src/shared/spans.ts";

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

test("a name after = is a value, whatever the attribute", () => {
  const classes = classesOf('container db "DB" shape=database color=red below web');
  assert.equal(classes.get("database"), "tok-value");
  assert.equal(classes.get("red"), "tok-value");
  assert.equal(classes.get("db"), "tok-id");
  assert.equal(classes.get("web"), "tok-id");
});

test("hex, number and string values keep their own classes", () => {
  const classes = classesOf('container db "DB" color=#b8152f gap=80 tech="SQL"');
  assert.equal(classes.get("#b8152f"), "tok-hex");
  assert.equal(classes.get("80"), "tok-number");
  assert.equal(classes.get('"SQL"'), "tok-string");
});

test("an element named like a value is a plain name", () => {
  assert.equal(classesOf('system red "Red"').get("red"), "tok-id");
});

test("an arrow is not coloured like = or a brace", () => {
  const classes = classesOf('system shop "Shop" {\n  web -> api "Calls" tech="HTTPS"\n}');
  assert.equal(classes.get("->"), "tok-arrow");
  assert.equal(classes.get("="), "tok-operator");
  assert.equal(classes.get("{"), "tok-operator");
});

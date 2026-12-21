// Completion, hover and templates in the playground's editor. Every word comes
// from GET /language; language.json is that reply (tests/adapters/web checks it
// still matches). "|" marks the cursor.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { completeAt, declarationAt, matching, templateAt, type Vocabulary } from "../src/core/completion.ts";
import { lexTokens } from "../src/shared/tokens.ts";

const LANGUAGE: Vocabulary = JSON.parse(readFileSync(new URL("./language.json", import.meta.url), "utf8"));

const MANGAHUB = [
  'person reader "Reader"',
  'person admin  "Admin" below reader gap=320',
  "",
  'system mangahub "MangaHub" {',
  '  container tui "TUI client" shape=browser',
  "      right-of reader gap=230",
  '  container release "Release CLI" shape=terminal',
  '  container backend "Backend" tech="Go, Gin"',
  '  container redis "Redis" shape=database',
  "}",
  "",
].join("\n");

function at(marked: string, explicit = false) {
  const pos = marked.indexOf("|");
  const text = marked.slice(0, pos) + marked.slice(pos + 1);
  return completeAt(text, lexTokens(text), pos, LANGUAGE, explicit);
}

const words = (marked: string, explicit = false): string[] | null => at(marked, explicit)?.words ?? null;

test("after shape= the container shapes are offered in order", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" shape=|`), ["box", "terminal", "browser", "database"]);
});

test("a typed prefix narrows the values and sets where the word starts", { todo: "red" }, () => {
  const text = `${MANGAHUB}container web "Web" shape=b|`;
  const result = at(text);
  assert.deepEqual(result?.words, ["box", "browser"]);
  assert.equal(result?.from, text.indexOf("|") - 1);
});

test("after a relationship's from= the sides are offered", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}reader -> tui "Uses" from=|`), ["top", "right", "bottom", "left"]);
});

test("statement keywords are offered at the start of a line", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}c|`), ["container"]);
  assert.deepEqual(words(`${MANGAHUB}p|`), ["person"]);
});

test("inside a system block only the statements it holds are offered", { todo: "red" }, () => {
  const text = MANGAHUB.replace("}", "  |\n}");
  assert.deepEqual(words(text, true), ["container"]);
});

test("at a relationship's start the declared ids are offered too, alphabetically", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}re|`), ["reader", "redis", "release"]);
});

test("after a placement keyword the declared ids matching the prefix are offered", { todo: "red" }, () => {
  const text = MANGAHUB.replace("right-of reader", "right-of re|");
  assert.deepEqual(words(text), ["reader", "redis", "release"]);
});

test("after -> the declared ids are offered", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}reader -> b|`), ["backend"]);
});

test("an element's attributes and placement words follow its name", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" |`, true), [
    "desc", "tech", "shape", "color",
    "right-of", "left-of", "above", "below",
    "align-left", "align-right", "align-center", "align-top", "align-bottom", "align-middle",
  ]);
});

test("an attribute already given is not offered again", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" desc="x" shape=box t|`), ["tech"]);
});

test("a system takes attributes but no placement", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}system shop "Shop" |`, true), ["desc", "color"]);
});

test("a deeper-indented line continues the statement above", { todo: "red" }, () => {
  const text = MANGAHUB.replace("      right-of reader gap=230", "      right-of reader gap=230\n      d|");
  assert.deepEqual(words(text), ["desc"]);
});

test("after theme the element kinds are offered", { todo: "red" }, () => {
  assert.deepEqual(words(`${MANGAHUB}theme |`, true), ["person", "system", "container"]);
});

test("nothing is offered while naming a new element, in a string or in a comment", { todo: "red" }, () => {
  assert.equal(words(`${MANGAHUB}container re|`), null);
  assert.equal(words(`${MANGAHUB}container web "re|`), null);
  assert.equal(words(`${MANGAHUB}// re|`), null);
});

test("without a prefix the list opens only after = or when asked", { todo: "red" }, () => {
  assert.equal(words(`${MANGAHUB}container web "Web" |`), null);
});

test("prefix matching ignores case and keeps the order", { todo: "red" }, () => {
  assert.deepEqual(matching(["reader", "Redis", "tui", "release"], "re"), ["reader", "Redis", "release"]);
});

test("hovering an id finds its declaration and line", { todo: "red" }, () => {
  const pos = MANGAHUB.indexOf("right-of reader") + "right-of r".length;
  assert.deepEqual(declarationAt(MANGAHUB, lexTokens(MANGAHUB), pos, LANGUAGE), {
    text: 'person reader "Reader"',
    line: 1,
  });
});

test("hovering a word that is not a declared id finds nothing", { todo: "red" }, () => {
  const pos = MANGAHUB.indexOf("browser") + 2;
  assert.equal(declarationAt(MANGAHUB, lexTokens(MANGAHUB), pos, LANGUAGE), null);
});

test("Tab after container gives a template with the first shape", { todo: "red" }, () => {
  const text = `${MANGAHUB}container`;
  assert.deepEqual(templateAt(text, lexTokens(text), text.length, LANGUAGE), {
    from: text.length - "container".length,
    template: 'container ${id} "${Name}" shape=${box}',
  });
});

test("Tab after person gives a template without attributes", { todo: "red" }, () => {
  const text = `${MANGAHUB}person`;
  assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template, 'person ${id} "${Name}"');
});

test("Tab after system gives a template with an empty block", { todo: "red" }, () => {
  const text = `${MANGAHUB}system`;
  assert.equal(
    templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template,
    'system ${id} "${Name}" {\n\t${}\n}',
  );
});

test("no template for a word that is not a keyword or not at the start of a line", { todo: "red" }, () => {
  for (const text of [`${MANGAHUB}contain`, `${MANGAHUB}theme container`, `${MANGAHUB}theme`]) {
    assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE), null, text);
  }
});

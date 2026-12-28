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

test("after shape= the container shapes are offered in order", () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" shape=|`), ["box", "terminal", "browser", "database"]);
});

test("a typed prefix narrows the values and sets where the word starts", () => {
  const text = `${MANGAHUB}container web "Web" shape=b|`;
  const result = at(text);
  assert.deepEqual(result?.words, ["box", "browser"]);
  assert.equal(result?.from, text.indexOf("|") - 1);
});

test("after a relationship's from= the sides are offered in the reference's order", () => {
  assert.deepEqual(words(`${MANGAHUB}reader -> tui "Uses" from=|`), ["top", "bottom", "left", "right"]);
});

test("statement keywords are offered at the start of a line", () => {
  assert.deepEqual(words(`${MANGAHUB}s|`), ["system"]);
  assert.deepEqual(words(`${MANGAHUB}p|`), ["person"]);
});

test("inside a system block the statement it holds is offered, and the ids that start an arrow", () => {
  const text = MANGAHUB.replace("}", "  |\n}");
  assert.deepEqual(words(text, true), ["container", "admin", "backend", "mangahub", "reader", "redis", "release", "tui"]);
});

test("at a relationship's start the declared ids are offered too, alphabetically", () => {
  assert.deepEqual(words(`${MANGAHUB}re|`), ["reader", "redis", "release"]);
});

test("after a placement keyword the declared ids matching the prefix are offered", () => {
  const text = MANGAHUB.replace("right-of reader", "right-of re|");
  assert.deepEqual(words(text), ["reader", "redis", "release"]);
});

test("after -> the declared ids are offered", () => {
  assert.deepEqual(words(`${MANGAHUB}reader -> b|`), ["backend"]);
});

test("an element's attributes and placement words follow its name", () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" |`, true), [
    "desc", "tech", "shape", "color",
    "left-of", "right-of", "above", "below",
  ]);
});

test("an attribute already given is not offered again", () => {
  assert.deepEqual(words(`${MANGAHUB}container web "Web" desc="x" shape=box t|`), ["tech"]);
});

test("a system takes attributes and placement", () => {
  assert.deepEqual(words(`${MANGAHUB}system shop "Shop" |`, true)?.slice(0, 3), ["desc", "color", "left-of"]);
});

test("a deeper-indented line continues the statement above", () => {
  const text = MANGAHUB.replace("      right-of reader gap=230", "      right-of reader gap=230\n      d|");
  assert.deepEqual(words(text), ["desc"]);
});

test("after theme the element kinds are offered", () => {
  assert.deepEqual(words(`${MANGAHUB}theme |`, true), ["person", "system", "container", "component"]);
});

test("nothing is offered while naming a new element, in a string or in a comment", () => {
  assert.equal(words(`${MANGAHUB}container re|`), null);
  assert.equal(words(`${MANGAHUB}container web "re|`), null);
  assert.equal(words(`${MANGAHUB}// re|`), null);
});

test("without a prefix the list opens only after = or when asked", () => {
  assert.equal(words(`${MANGAHUB}container web "Web" |`), null);
});

test("a word typed in full closes the list, so that Enter starts a new line", () => {
  assert.equal(words("system|"), null);
  assert.equal(words(`${MANGAHUB}system shop "Shop" color=green|`), null);
  assert.equal(words(`${MANGAHUB}reader -> tui|`), null);
  assert.deepEqual(words("syste|"), ["system"]);
});

test("it closes also when a longer word starts the same, and Ctrl+Space still lists both", () => {
  const ids = 'container web "Web"\ncontainer web2 "Web 2"\nperson a "A"\n';
  assert.equal(words(`${ids}a -> web|`), null);
  assert.deepEqual(words(`${ids}a -> we|`), ["web", "web2"]);
  assert.deepEqual(words(`${ids}a -> web|`, true), ["web", "web2"]);
});

test("a word in the wrong case is not typed in full", () => {
  assert.deepEqual(words('container Redis "Redis"\nperson a "A"\na -> redis|'), ["Redis"]);
});

test("prefix matching ignores case and keeps the order", () => {
  assert.deepEqual(matching(["reader", "Redis", "tui", "release"], "re"), ["reader", "Redis", "release"]);
});

test("hovering an id finds its declaration and line", () => {
  const pos = MANGAHUB.indexOf("right-of reader") + "right-of r".length;
  assert.deepEqual(declarationAt(MANGAHUB, lexTokens(MANGAHUB), pos, LANGUAGE), {
    text: 'person reader "Reader"',
    line: 1,
  });
});

test("hovering a word that is not a declared id finds nothing", () => {
  const pos = MANGAHUB.indexOf("browser") + 2;
  assert.equal(declarationAt(MANGAHUB, lexTokens(MANGAHUB), pos, LANGUAGE), null);
});

test("a container is offered, with a template that has the first shape, only inside a system", () => {
  assert.equal(words(`${MANGAHUB}c|`), null);
  assert.equal(templateAt("container", lexTokens("container"), 9, LANGUAGE), null);

  const text = 'system shop "Shop" {\n  container';
  assert.deepEqual(words('system shop "Shop" {\n  c|'), ["container"]);
  assert.deepEqual(templateAt(text, lexTokens(text), text.length, LANGUAGE), {
    from: text.length - "container".length,
    template: 'container ${id} "${Name}" shape=${box}',
  });
});

test("after color= the color names are offered, on any element and on a theme", () => {
  const names = ["green", "blue", "orange", "red", "purple", "teal", "magenta", "brown", "grey"];
  assert.deepEqual(words(`${MANGAHUB}system shop "Shop" color=|`), names);
  assert.deepEqual(words(`${MANGAHUB}theme person color=|`), names);
  assert.deepEqual(words(`${MANGAHUB}system shop "Shop" color=gr|`), ["green", "grey"]);
});

test("Tab after person gives a template without attributes", () => {
  const text = `${MANGAHUB}person`;
  assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template, 'person ${id} "${Name}"');
});

test("Tab after system gives a template with an empty block", () => {
  const text = `${MANGAHUB}system`;
  assert.equal(
    templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template,
    'system ${id} "${Name}" {\n\t${}\n}',
  );
});

test("a group is offered at the start of a line, with a template that has no id", () => {
  assert.deepEqual(words(`${MANGAHUB}gr|`), ["group"]);
  const text = `${MANGAHUB}group`;
  assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template, 'group "${Name}" {\n\t${}\n}');
});

test("nothing is offered where a group's name goes", () => {
  assert.equal(words("group |", true), null);
  assert.equal(words('group "Bank" |', true), null);
});

test("inside a group people and systems are offered", () => {
  assert.deepEqual(words('group "Bank" {\n  |\n}', true), ["person", "system"]);
  assert.deepEqual(words('group "Bank" {\n  system atm "ATM" {\n    |\n  }\n}', true), ["container", "atm"]);
});

test("a component is offered, with its template, only inside a container", () => {
  assert.equal(words(`${MANGAHUB}comp|`), null);
  assert.equal(templateAt("component", lexTokens("component"), 9, LANGUAGE), null);

  const text = 'container web "Web" {\n  component';
  assert.deepEqual(words('container web "Web" {\n  comp|'), ["component"]);
  assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE)?.template, 'component ${id} "${Name}"');
});

test("no template for a word that is not a keyword or not at the start of a line", () => {
  for (const text of [`${MANGAHUB}contain`, `${MANGAHUB}theme container`, `${MANGAHUB}theme`]) {
    assert.equal(templateAt(text, lexTokens(text), text.length, LANGUAGE), null, text);
  }
});

test("a box in a group can be placed on a line of its own", () => {
  assert.ok(words('group "Bank" {\n  system atm "ATM"\n  atm |\n}', true)?.includes("right-of"));
  assert.ok(words('group "Bank" {\n  system atm "ATM"\n  system pay "Pay"\n  atm below |\n}', true)?.includes("pay"));
});

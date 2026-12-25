// Completion inside view statements, one test per cursor position. Every word comes
// from GET /language (language.json); "|" marks the cursor.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { completeAt, declarationAt, type Vocabulary } from "../src/core/completion.ts";
import { lexTokens } from "../src/shared/tokens.ts";

const LANGUAGE: Vocabulary = JSON.parse(readFileSync(new URL("./language.json", import.meta.url), "utf8"));

const MODEL = [
  'person reader "Reader"',
  'system mangahub "MangaHub" {',
  '  container tui "TUI client"',
  '  container backend "Backend" {',
  '    component library "library"',
  "  }",
  "}",
  'system anilist "AniList API"',
  'tui -> library "Updates progress using"',
  "",
].join("\n");

const IDS = ["anilist", "backend", "library", "mangahub", "reader", "tui"];
const DIRECTIONS = ["left-of", "right-of", "above", "below"];
const PLACEMENT = [...DIRECTIONS, "align-left", "align-right", "align-center", "align-top", "align-bottom", "align-middle"];

/** `explicit` is Ctrl+Space. */
function words(marked: string, explicit = true): string[] | null {
  const text = MODEL + marked.replace("|", "");
  const pos = MODEL.length + marked.indexOf("|");
  return completeAt(text, lexTokens(text), pos, LANGUAGE, explicit)?.words ?? null;
}

const inView = (lines: string, explicit = true): string[] | null =>
  words(`view containers mangahub {\n${lines}\n}\n`, explicit);

test("view is offered at the start of a line, outside every block", () => {
  assert.deepEqual(words("v|", false), ["view"]);
  assert.equal(words("system shop \"Shop\" {\n  v|\n}"), null);
  assert.equal(inView("  v|"), null);
});

test("after view the view kinds are offered", () => {
  assert.deepEqual(words("view |"), ["landscape", "context", "containers", "components"]);
  assert.deepEqual(words("view cont|", false), ["context", "containers"]);
});

test("after a view kind the elements it can take as its scope are offered", () => {
  assert.deepEqual(words("view context |"), ["anilist", "mangahub"]);
  assert.deepEqual(words("view containers |"), ["anilist", "mangahub"]);
  assert.deepEqual(words("view components |"), ["backend", "tui"]);
  assert.deepEqual(words("view components b|", false), ["backend"]);
});

test("nothing follows landscape, a scope or an unknown kind", () => {
  assert.equal(words("view landscape |"), null);
  assert.equal(words("view context mangahub |"), null);
  assert.equal(words("view contexts |"), null);
  assert.equal(words("view container |"), null);
});

test("the line after a view without a block starts a new statement", () => {
  assert.deepEqual(words("view context mangahub\nre|", false), ["reader"]);
  assert.deepEqual(words("view context\nre|", false), ["reader"]);
  assert.deepEqual(words("view landscape\nv|", false), ["view"]);
});

test("a view line starts with hide or an element", () => {
  assert.deepEqual(inView("  |"), ["hide", ...IDS]);
  assert.deepEqual(inView("  h|", false), ["hide"]);
  assert.deepEqual(words("view landscape {\n  |"), ["hide", ...IDS]);
});

test("the next line of a view starts afresh after every kind of line", () => {
  for (const line of [
    "tui right-of reader gap=230",
    "tui right-of reader",
    "tui x: 0 y: 40",
    "hide anilist",
    "reader -> tui from=right",
    "reader -> tui",
  ]) {
    assert.deepEqual(inView(`  ${line}\n  |`), ["hide", ...IDS], line);
  }
});

test("after an element in a view the placement words are offered", () => {
  assert.deepEqual(inView("  tui |"), PLACEMENT);
  assert.deepEqual(inView("  tui r|", false), ["right-of"]);
  assert.deepEqual(inView("  reader right-of tui\n  tui b|", false), ["below"]);
});

test("after a placement word in a view the other elements are offered", () => {
  assert.deepEqual(inView("  tui right-of |"), IDS.filter((id) => id !== "tui"));
  assert.deepEqual(inView("  tui align-top re|", false), ["reader"]);
});

test("after a placement's target gap and further placement words are offered", () => {
  assert.deepEqual(inView("  tui right-of reader |"), [...PLACEMENT, "gap"]);
  assert.deepEqual(inView("  tui align-top reader |"), PLACEMENT);
  assert.deepEqual(inView("  tui right-of reader gap=230 |"), PLACEMENT);
});

test("after an axis in a view the placement words are offered", () => {
  assert.deepEqual(inView("  tui x: |"), PLACEMENT);
  assert.deepEqual(inView("  tui x: right-of reader y: b|", false), ["below"]);
});

test("a deeper-indented line continues the view line above", () => {
  assert.deepEqual(inView("  tui right-of reader\n      g|", false), ["gap"]);
  assert.deepEqual(inView("  reader -> tui\n      f|", false), ["from"]);
});

test("after hide the elements are offered, but not the view's scope", () => {
  assert.deepEqual(inView("  hide |"), IDS.filter((id) => id !== "mangahub"));
  assert.deepEqual(inView("  hide a|", false), ["anilist"]);
  assert.equal(inView("  hide anilist |"), null);
});

test("after -> in a view the elements are offered", () => {
  assert.deepEqual(inView("  reader -> |"), IDS);
  assert.deepEqual(inView("  reader -> t|", false), ["tui"]);
});

test("an arrow in a view takes from and to, each once, and no other attribute", () => {
  assert.deepEqual(inView("  reader -> tui |"), ["from", "to"]);
  assert.deepEqual(inView("  reader -> tui from=right |"), ["to"]);
  assert.deepEqual(inView("  reader -> tui from=right to=left |"), null);
});

test("after from= and to= in a view the sides are offered without asking", () => {
  assert.deepEqual(inView("  reader -> tui from=|", false), ["top", "bottom", "left", "right"]);
  assert.deepEqual(inView("  reader -> tui from=right to=l|", false), ["left"]);
});

test("a view changes nothing in what is offered outside it", () => {
  for (const line of [`container web "Web" |`, `reader -> tui "Uses" |`]) {
    assert.deepEqual(words(`${line}\nview landscape\n`), words(`${line}\n`));
  }
});

test("a view kind is not taken for an element of the same name", () => {
  const text = `${MODEL}system context "Context"\nview context mangahub\n`;
  assert.equal(declarationAt(text, lexTokens(text), text.lastIndexOf("context") + 2, LANGUAGE), null);
  assert.deepEqual(declarationAt(text, lexTokens(text), text.lastIndexOf("mangahub") + 2, LANGUAGE), {
    text: 'system mangahub "MangaHub"',
    line: 2,
  });
});

const inBackend = (line: string): string[] | null => {
  const text = MODEL.replace('    component library "library"\n', `    component library "library"\n${line.replace("|", "")}\n`);
  const pos = text.indexOf(line.replace("|", "")) + line.indexOf("|");
  return completeAt(text, lexTokens(text), pos, LANGUAGE, true)?.words ?? null;
};

test("a line that starts with an element in the braces of another takes a placement", () => {
  assert.deepEqual(inBackend("    tui |"), PLACEMENT);
  assert.deepEqual(inBackend("    tui right-of |"), IDS.filter((id) => id !== "tui"));
  assert.deepEqual(inBackend("    tui right-of library |"), [...PLACEMENT, "gap"]);
});

test("an arrow there is completed as elsewhere", () => {
  assert.deepEqual(inBackend("    tui -> |"), IDS);
  assert.deepEqual(inBackend('    tui -> library "Uses" from=|'), ["top", "bottom", "left", "right"]);
});

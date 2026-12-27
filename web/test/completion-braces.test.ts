// Completion of a placement line in the braces of an element. Every word comes from
// GET /language (language.json); "|" marks the cursor.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { completeAt, type Vocabulary } from "../src/core/completion.ts";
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
const PLACEMENT = ["left-of", "right-of", "above", "below", "align-left", "align-right", "align-center", "align-top", "align-bottom", "align-middle"];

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

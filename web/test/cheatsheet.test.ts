// The syntax panel's lines (docs/design.md, "Syntax reference"), from language.json.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { cheatSections } from "../src/core/cheatsheet.ts";
import type { LanguageReference } from "../src/shared/api.ts";

const LANGUAGE: LanguageReference = JSON.parse(readFileSync(new URL("./language.json", import.meta.url), "utf8"));
const lines = (title: string): string[] =>
  (cheatSections(LANGUAGE).find((s) => s.title === title)?.lines ?? []).map((l) => (l.heading ? `# ${l.code}` : l.code));

test("the sections are statements, attributes, placement and views", () => {
  assert.deepEqual(cheatSections(LANGUAGE).map((s) => s.title), ["Statements", "Attributes", "Placement", "Views"]);
});

test("statements are written as you type them, the arrow after the elements", () => {
  assert.deepEqual(lines("Statements"), [
    'person id "Name"',
    'system id "Name"',
    'system id "Name" { containers }',
    'container id "Name" { components }',
    'component id "Name"',
    'a -> b "Description"',
    'group "Name" { people and systems }',
    "theme person color=green",
  ]);
});

test("attributes are grouped by what takes them, those of every element first", () => {
  assert.deepEqual(lines("Attributes"), [
    "# Any element",
    'desc="Description"',
    "color=green  color=#3b7a1e",
    "green | blue | orange | red | purple | teal | magenta | brown | grey",
    "# Containers",
    'tech="Technology"  shape=database',
    "box | terminal | browser | database",
    "# Components",
    'tech="Technology"',
    "# Arrows",
    'tech="Technology"  from=right  to=left',
    "top | bottom | left | right",
  ]);
});

test("placement starts with an example on both axes, then the words and coordinates", () => {
  assert.deepEqual(lines("Placement"), [
    "right-of tui gap=230  below tui",
    "left-of | right-of | above | below",
    "align-left | align-right | align-center | align-top | align-bottom | align-middle",
    "x: 120  y: 400",
  ]);
});

test("views end with one that hides an element", () => {
  assert.deepEqual(lines("Views"), [
    "view landscape",
    "view context shop",
    "view containers shop { placement }",
    "view components api { placement }",
    "view containers shop { hide customer }",
  ]);
});

test("only the lists of choices are muted", () => {
  const muted = cheatSections(LANGUAGE).flatMap((s) => s.lines.filter((l) => l.choices).map((l) => l.code.split(" ")[0]));
  assert.deepEqual(muted, ["green", "box", "top", "left-of", "align-left"]);
});

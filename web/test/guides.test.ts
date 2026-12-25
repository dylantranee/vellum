import { test } from "node:test";
import assert from "node:assert/strict";
import { blocks } from "../src/core/blocks.ts";
import { blockSpans, guideColumns, indentWidth } from "../src/core/guides.ts";
import { lexTokens } from "../src/shared/tokens.ts";

const spansOf = (source: string) => blockSpans(source, blocks(lexTokens(source), "{", "}"));
const columnsOf = (source: string, tabSize = 2): number[][] =>
  guideColumns(source.split("\n").map((line) => indentWidth(line, tabSize)), spansOf(source));

test("a line gets one guide for each block around it", () => {
  assert.deepEqual(columnsOf("system s {\n  container a {\n    component b\n  }\n}\na -> b"), [[], [0], [0, 2], [0], [], []]);
});

test("a line broken by hand gets no more guides than its statement", () => {
  assert.deepEqual(columnsOf('system s {\n  container a "A"\n      desc="B"\n}'), [[], [0], [0], []]);
});

test("a block's guide stands under its statement when the brace is on a later line", () => {
  assert.deepEqual(columnsOf('system s "S"\n    desc="D" {\n  container a "A"\n}'), [[], [], [0], []]);
});

test("guides follow blocks that are indented by more than two spaces", () => {
  assert.deepEqual(columnsOf("system s {\n    container a {\n        component b\n    }\n}"), [[], [0], [0, 4], [0], []]);
});

test("a tab counts as the tab width", () => {
  assert.deepEqual(columnsOf("system s {\n\tcontainer a {\n\t\tcomponent b\n\t}\n}", 4), [[], [0], [0, 4], [0], []]);
});

test("a blank line gets the guides of the blocks around it", () => {
  assert.deepEqual(columnsOf("system s {\n  container a {\n\n  }\n\n}\n\n"), [[], [0], [0, 2], [0], [0], [], [], []]);
});

test("a guide never touches text that is not indented", () => {
  assert.deepEqual(columnsOf("system s {\ncontainer a\n}"), [[], [], []]);
});

test("two blocks opened on one line share a guide", () => {
  assert.deepEqual(columnsOf("system s { container a {\n  component b\n} }"), [[], [0], []]);
});

test("a block closed on its own line spans nothing", () => {
  assert.deepEqual(spansOf("system a { }\nb"), []);
});

test("a block spans from its opening line to its closing one", () => {
  assert.deepEqual(spansOf("system a {\n  container b {\n  }\n}"), [[1, 2], [0, 3]]);
});

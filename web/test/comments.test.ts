// Ctrl+/ in the editor (docs/design.md, "Keyboard shortcuts") comments lines out with //.
import { test } from "node:test";
import assert from "node:assert/strict";
import { EditorState, type Transaction } from "@codemirror/state";
import { toggleComment } from "@codemirror/commands";
import { lineComments } from "../src/shared/comments.ts";

function toggle(doc: string, anchor: number, head = anchor): string {
  let state = EditorState.create({ doc, selection: { anchor, head }, extensions: [lineComments] });
  toggleComment({ state, dispatch: (tr: Transaction) => (state = tr.state) });
  return state.doc.toString();
}

const BLOCK = 'system s "S" {\n  container a "A"\n  container b "B"\n}';
const COMMENTED = 'system s "S" {\n  // container a "A"\n  // container b "B"\n}';

test("the cursor's line is commented out after its indentation, and back", () => {
  assert.equal(toggle('  person p "P"', 5), '  // person p "P"');
  assert.equal(toggle('  // person p "P"', 5), '  person p "P"');
});

test("every selected line is commented out, and back", () => {
  assert.equal(toggle(BLOCK, BLOCK.indexOf("container a"), BLOCK.indexOf('"B"')), COMMENTED);
  assert.equal(toggle(COMMENTED, COMMENTED.indexOf("container a"), COMMENTED.indexOf('"B"')), BLOCK);
});

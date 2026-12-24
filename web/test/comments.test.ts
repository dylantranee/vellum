// Ctrl+/ in the editor (docs/design.md, "Keyboard shortcuts") comments lines out with //.
import { test } from "node:test";
import assert from "node:assert/strict";
import { EditorState, type Transaction } from "@codemirror/state";
import { codeFolding, foldEffect, foldedRanges } from "@codemirror/language";
import { lineComments, toggleComments } from "../src/shared/comments.ts";

function toggle(doc: string, anchor: number, head = anchor): string {
  let state = EditorState.create({ doc, selection: { anchor, head }, extensions: [lineComments] });
  toggleComments({ state, dispatch: (tr: Transaction) => (state = tr.state) });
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

const FOLDED = 'person p "P"\n' + BLOCK + '\nperson q "Q"';

function folded(cursor: string): EditorState {
  const state = EditorState.create({
    doc: FOLDED,
    selection: { anchor: FOLDED.indexOf(cursor) },
    extensions: [lineComments, codeFolding()],
  });
  return state.update({ effects: foldEffect.of({ from: FOLDED.indexOf("{") + 1, to: FOLDED.indexOf("}") }) }).state;
}

function run(state: EditorState): EditorState {
  toggleComments({ state, dispatch: (tr: Transaction) => (state = tr.state) });
  return state;
}

/** The text with each fold drawn as the editor draws it. */
function shown(state: EditorState): string {
  let text = state.doc.toString();
  const found: [number, number][] = [];
  foldedRanges(state).between(0, state.doc.length, (from, to) => void found.push([from, to]));
  for (const [from, to] of found.reverse()) text = `${text.slice(0, from)}⋯${text.slice(to)}`;
  return text;
}

for (const [where, cursor] of [["start", "system"], ["closing brace", "}"]] as const) {
  test(`a folded block is commented out whole and stays folded, and back, from its ${where}`, () => {
    const out = run(folded(cursor));
    assert.equal(
      out.doc.toString(),
      'person p "P"\n// system s "S" {\n//   container a "A"\n//   container b "B"\n// }\nperson q "Q"',
    );
    assert.equal(shown(out), 'person p "P"\n// system s "S" {⋯}\nperson q "Q"');
    const back = run(out);
    assert.equal(back.doc.toString(), FOLDED);
    assert.equal(shown(back), 'person p "P"\nsystem s "S" {⋯}\nperson q "Q"');
  });
}

test("a selection that ends where a folded line starts leaves the block alone", () => {
  const state = folded("person p").update({ selection: { anchor: 0, head: FOLDED.indexOf("system") } }).state;
  assert.equal(run(state).doc.toString(), `// ${FOLDED}`);
});

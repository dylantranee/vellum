// Indentation as you type (docs/design.md, "Editor"): Enter after an opening
// brace goes one level in, and a closing brace lines up with its block.
import { test } from "node:test";
import assert from "node:assert/strict";
import { EditorState, type StateCommand, type Transaction } from "@codemirror/state";
import { indentUnit } from "@codemirror/language";
import { insertNewlineAndIndent } from "@codemirror/commands";
import { blockIndent, tabKey } from "../src/shared/indent.ts";

/** `|` marks the cursor. */
function at(marked: string): EditorState {
  const pos = marked.indexOf("|");
  return EditorState.create({
    doc: marked.replace("|", ""),
    selection: { anchor: pos },
    extensions: [indentUnit.of("  "), EditorState.tabSize.of(2), blockIndent({ open: "{", close: "}" })],
  });
}

function marked(state: EditorState): string {
  const text = state.doc.toString();
  const pos = state.selection.main.head;
  return `${text.slice(0, pos)}|${text.slice(pos)}`;
}

function enter(source: string): string {
  let state = at(source);
  insertNewlineAndIndent({ state, dispatch: (tr: Transaction) => (state = tr.state) });
  return marked(state);
}

function type(source: string, text: string): string {
  const state = at(source);
  return marked(state.update(state.replaceSelection(text), { userEvent: "input.type" }).state);
}

test("Enter between braces opens an indented line and puts the closing brace below", () => {
  assert.equal(enter('system s "S" {|}'), 'system s "S" {\n  |\n}');
  assert.equal(enter('  container a "A" {|}'), '  container a "A" {\n    |\n  }');
});

test("Enter between spaced braces still lines the closing brace up with its block", () => {
  assert.equal(enter('  container a "A" {| }'), '  container a "A" {\n  |}');
});

test("Enter after an opening brace goes one level in, past a comment too", () => {
  assert.equal(enter('system s "S" {|\n}'), 'system s "S" {\n  |\n}');
  assert.equal(enter('system s "S" { // parts|\n}'), 'system s "S" { // parts\n  |\n}');
});

test("Enter anywhere else keeps the line's indentation", () => {
  assert.equal(enter('system s "S" {\n  container a "A"|\n}'), 'system s "S" {\n  container a "A"\n  |\n}');
  assert.equal(enter('person p "P"|'), 'person p "P"\n|');
});

test("a brace in a string or a comment does not indent", () => {
  assert.equal(enter('person p "P {|}"'), 'person p "P {\n|\n}"');
  assert.equal(enter("// nor {|"), "// nor {\n|");
});

test("a closing brace typed on a blank line lines up with its block", () => {
  assert.equal(type('system s "S" {\n  container a "A" {\n    |', "}"), 'system s "S" {\n  container a "A" {\n  }|');
  assert.equal(type('system s "S" {\n  container a "A" {\n  }\n  |', "}"), 'system s "S" {\n  container a "A" {\n  }\n}|');
});

test("a closing brace without a block stays where it is typed", () => {
  assert.equal(type("  |", "}"), "  }|");
});

/** `[` and `]` mark a selection, `|` a cursor. */
function press(run: StateCommand, source: string): string {
  let state = source.includes("[")
    ? EditorState.create({
        doc: source.replace(/[[\]]/g, ""),
        selection: { anchor: source.indexOf("["), head: source.indexOf("]") - 1 },
        extensions: [indentUnit.of("  ")],
      })
    : at(source);
  run({ state, dispatch: (tr: Transaction) => (state = tr.state) });
  return source.includes("[") ? state.doc.toString() : marked(state);
}

test("Tab adds two spaces at the cursor and leaves the line's indentation alone", () => {
  assert.equal(press(tabKey.run, 'person a| "A"'), 'person a  | "A"');
  assert.equal(press(tabKey.run, '  person a "A"|'), '  person a "A"  |');
});

test("Tab in the indentation moves the line", () => {
  assert.equal(press(tabKey.run, '|person a "A"'), '  |person a "A"');
  assert.equal(press(tabKey.run, '  |person a "A"'), '    |person a "A"');
});

test("Tab indents the selected lines and replaces no text", () => {
  assert.equal(press(tabKey.run, "a -> [b]"), "  a -> b");
  assert.equal(press(tabKey.run, "a[b\nc]d"), "  ab\n  cd");
});

test("Shift+Tab takes one level off the line, wherever the cursor is", () => {
  assert.equal(press(tabKey.shift, '    person a| "A"'), '  person a| "A"');
});

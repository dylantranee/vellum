// Comments in .c4. Mod-/ comments the selected lines out with //, or back in. A folded
// block counts as one line, so all of it is commented and it stays folded. Enter inside
// a comment keeps the rest of it a comment; at its end the new line is a plain one.
import { EditorSelection, EditorState, type ChangeSet, type Extension, type StateCommand } from "@codemirror/state";
import { keymap } from "@codemirror/view";
import { toggleComment } from "@codemirror/commands";
import { foldEffect, foldedRanges, unfoldEffect } from "@codemirror/language";
import { lexTokens } from "./tokens.ts";

const MARK = "//";

interface Span {
  from: number;
  to: number;
}

function foldsOn(state: EditorState, { from, to }: Span): Span[] {
  // A selection that ends at the start of a line does not take that line in.
  const end = to > from && state.doc.lineAt(to).from === to ? to - 1 : to;
  const found: Span[] = [];
  foldedRanges(state).between(state.doc.lineAt(from).from, state.doc.lineAt(end).to, (a, b) => {
    found.push({ from: a, to: b });
  });
  return found;
}

export const toggleComments: StateCommand = ({ state, dispatch }) => {
  const folds = state.selection.ranges.flatMap((range) => foldsOn(state, range));
  const ranges = state.selection.ranges.map((range) => {
    const inside = foldsOn(state, range);
    if (!inside.length) return range;
    return EditorSelection.range(
      Math.min(range.from, ...inside.map((fold) => fold.from)),
      Math.max(range.to, ...inside.map((fold) => state.doc.lineAt(fold.to).to)),
    );
  });
  const widened = state.update({ selection: EditorSelection.create(ranges, state.selection.mainIndex) }).state;
  let changes: ChangeSet | undefined;
  toggleComment({ state: widened, dispatch: (tr) => (changes = tr.changes) });
  if (!changes) return false;

  // The // before a closing brace lands outside the fold, so the fold grows over it.
  const effects = [];
  for (const fold of folds) {
    const from = changes.mapPos(fold.from, 1);
    const to = changes.mapPos(fold.to, -1);
    const grown = changes.mapPos(fold.to, 1);
    if (grown > to) effects.push(unfoldEffect.of({ from, to }), foldEffect.of({ from, to: grown }));
  }
  dispatch(state.update({ changes, selection: state.selection.map(changes, 1), effects }));
  return true;
};

export const splitComment: StateCommand = ({ state, dispatch }) => {
  if (state.readOnly) return false;
  const comments = lexTokens(state.doc.toString()).filter((token) => token.kind === "comment");
  const inside = state.selection.ranges.every(({ from, to }) =>
    comments.some((c) => c.from + MARK.length <= from && to <= c.to && state.sliceDoc(to, c.to).trim() !== ""),
  );
  if (!inside) return false;
  const split = state.changeByRange(({ from, to }) => {
    const line = state.doc.lineAt(from);
    const before = line.text.slice(0, from - line.from).trimEnd();
    const after = state.sliceDoc(to, line.to);
    const insert = `${state.lineBreak}${/^\s*/.exec(line.text)![0]}${MARK} `;
    const start = line.from + before.length;
    return {
      changes: { from: start, to: to + after.length - after.trimStart().length, insert },
      range: EditorSelection.cursor(start + insert.length),
    };
  });
  dispatch(state.update(split, { scrollIntoView: true, userEvent: "input" }));
  return true;
};

export const lineComments: Extension = [
  EditorState.languageData.of(() => [{ commentTokens: { line: MARK } }]),
  keymap.of([
    { key: "Mod-/", run: toggleComments },
    { key: "Enter", run: splitComment },
  ]),
];

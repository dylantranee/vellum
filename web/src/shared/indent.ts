// Indentation as you type: one level in after an opening brace, and a closing
// brace level with the line that opened its block. Elsewhere CodeMirror keeps the
// line's own indentation. Braces come from the lexer, so those in strings and
// comments do not count.
import { EditorState, type Extension, type StateCommand } from "@codemirror/state";
import { indentLess, indentMore } from "@codemirror/commands";
import { indentOnInput, indentService, indentUnit } from "@codemirror/language";
import { EditorView } from "@codemirror/view";
import { reindent } from "../core/pasteindent.ts";
import { lexTokens } from "./tokens.ts";
import type { LanguageReference } from "./api.ts";

export type Braces = Pick<LanguageReference["blocks"], "open" | "close">;

const tab: StateCommand = ({ state, dispatch }) => {
  if (state.selection.ranges.some((range) => !range.empty)) return indentMore({ state, dispatch });
  if (state.readOnly) return false;
  const spaces = state.replaceSelection(state.facet(indentUnit));
  dispatch(state.update(spaces, { scrollIntoView: true, userEvent: "input" }));
  return true;
};

/** Tab adds spaces at the cursor and indents only selected lines. */
export const tabKey = { key: "Tab", run: tab, shift: indentLess };

/** On a line of its own, pasted text lines up with its block; between braces it opens them. */
export function pasted(text: string, state: EditorState, { open, close }: Braces): string {
  const { from, to } = state.selection.main;
  const line = state.doc.lineAt(from);
  const before = line.text.slice(0, from - line.from);
  const unit = state.facet(indentUnit).length;
  if (before.trim() === "") {
    if (before) return reindent(text, before.length);
    const braces = lexTokens(state.sliceDoc(0, from)).filter((t) => t.kind === "literal");
    const depth = braces.reduce((n, t) => (t.text === open ? n + 1 : t.text === close ? Math.max(0, n - 1) : n), 0);
    return " ".repeat(depth * unit) + reindent(text, depth * unit);
  }
  const after = state.sliceDoc(to, state.doc.lineAt(to).to);
  if (!before.trimEnd().endsWith(open) || !after.trimStart().startsWith(close)) return text;
  const outer = /^ */.exec(line.text)![0];
  const inner = outer + " ".repeat(unit);
  // What stands before the closing brace stays there.
  const end = outer.slice(after.length - after.trimStart().length);
  return `\n${inner}${reindent(text.trimEnd(), inner.length)}\n${end}`;
}

export function blockIndent({ open, close }: Braces): Extension {
  const loneClose = { test: (text: string): boolean => text.trim() === close };
  return [
    indentService.of((context, pos) => {
      const before = lexTokens(context.state.doc.toString()).filter((t) => t.kind !== "comment" && t.to <= pos);
      if (context.textAfterPos(pos).trimStart().startsWith(close)) {
        const opened: number[] = [];
        for (const token of before) {
          if (token.kind !== "literal") continue;
          if (token.text === open) opened.push(token.from);
          else if (token.text === close) opened.pop();
        }
        const opener = opened.at(-1);
        return opener === undefined ? null : context.lineIndent(opener);
      }
      const last = before.at(-1);
      if (last?.kind !== "literal" || last.text !== open) return null;
      if (last.from < context.state.doc.lineAt(pos).from) return null;
      return context.lineIndent(last.from) + context.unit;
    }),
    EditorView.clipboardInputFilter.of((text, state) => pasted(text, state, { open, close })),
    EditorState.languageData.of(() => [{ indentOnInput: loneClose }]),
    indentOnInput(),
  ];
}

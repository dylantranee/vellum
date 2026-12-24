// Indentation as you type: one level in after an opening brace, and a closing
// brace level with the line that opened its block. Elsewhere CodeMirror keeps the
// line's own indentation. Braces come from the lexer, so those in strings and
// comments do not count.
import { EditorState, type Extension, type StateCommand } from "@codemirror/state";
import { indentLess, indentMore } from "@codemirror/commands";
import { indentOnInput, indentService, indentUnit } from "@codemirror/language";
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
    EditorState.languageData.of(() => [{ indentOnInput: loneClose }]),
    indentOnInput(),
  ];
}

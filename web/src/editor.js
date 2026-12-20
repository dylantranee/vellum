// The source editor: CodeMirror 6 with line numbers, bracket and quote pairing,
// two-space indentation on Tab and grammar-driven highlighting.
import { EditorState } from "@codemirror/state";
import {
  EditorView,
  drawSelection,
  highlightActiveLine,
  highlightActiveLineGutter,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { bracketMatching, indentUnit } from "@codemirror/language";
import { closeBrackets, closeBracketsKeymap } from "@codemirror/autocomplete";
import { grammarHighlighting } from "./highlight.js";

const theme = EditorView.theme({
  "&": { height: "100%", backgroundColor: "var(--paper)", color: "var(--graphite)" },
  ".cm-scroller": {
    fontFamily: "var(--mono)", fontSize: "var(--small)", lineHeight: "1.65",
    fontVariantLigatures: "none",
  },
  ".cm-content": { padding: "12px 0", caretColor: "var(--graphite)" },
  ".cm-gutters": {
    backgroundColor: "var(--paper)",
    color: "var(--lead)",
    border: "none",
    borderRight: "1px solid color-mix(in srgb, var(--lead) 35%, transparent)",
  },
  ".cm-lineNumbers .cm-gutterElement": { padding: "0 10px 0 14px", fontVariantNumeric: "tabular-nums" },
  ".cm-activeLine, .cm-activeLineGutter": { backgroundColor: "color-mix(in srgb, var(--vellum) 70%, transparent)" },
  ".cm-activeLineGutter": { color: "var(--graphite)" },
  "&.cm-focused": { outline: "none" },
  "&.cm-focused .cm-cursor": { borderLeftColor: "var(--graphite)" },
  ".cm-selectionBackground, &.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground":
    { backgroundColor: "color-mix(in srgb, var(--blue) 22%, transparent)" },
  ".cm-matchingBracket, &.cm-focused .cm-matchingBracket": {
    backgroundColor: "transparent",
    outline: "1px solid var(--blue)",
  },
});

/** Mount the editor in `parent`. `onChange(text)` runs after every document change. */
export function createEditor(parent, { doc = "", onChange = () => {}, extensions = [] } = {}) {
  return new EditorView({
    parent,
    state: EditorState.create({
      doc,
      extensions: [
        lineNumbers(),
        highlightActiveLineGutter(),
        highlightActiveLine(),
        history(),
        drawSelection(),
        bracketMatching(),
        closeBrackets(),
        indentUnit.of("  "),
        EditorState.tabSize.of(2),
        keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, indentWithTab]),
        grammarHighlighting,
        theme,
        EditorView.contentAttributes.of({ "aria-label": "Diagram source" }),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) onChange(update.state.doc.toString());
        }),
        ...extensions,
      ],
    }),
  });
}

/** Replace the whole document as one undoable transaction. */
export function replaceSource(view, text) {
  view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: text } });
}

/** Offset of a 1-based line and 1-based column, clamped to the document. */
export function offsetAt(state, line, col) {
  const l = state.doc.line(Math.min(Math.max(line, 1), state.doc.lines));
  return Math.min(l.from + Math.max(col - 1, 0), l.to);
}

/** Put the cursor at a 1-based line and column, scrolled into view. */
export function moveCursor(view, line, col) {
  const pos = offsetAt(view.state, line, col);
  view.dispatch({ selection: { anchor: pos }, scrollIntoView: true });
  view.focus();
}

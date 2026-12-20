// The source editor: CodeMirror 6 with line numbers, bracket and quote pairing,
// two-space indentation on Tab and grammar-driven highlighting.
import { EditorState, type Extension } from "@codemirror/state";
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
import { lintGutter } from "@codemirror/lint";
import { grammarHighlighting } from "./highlight";

// Redline markup for errors: a wavy underline and a gutter tick, both in --redline.
const REDLINE = "%23c8322b";
const squiggle = `url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="6" height="3"><path d="M0 2.5 L1.5 0.5 L3 2.5 L4.5 0.5 L6 2.5" fill="none" stroke="${REDLINE}" stroke-width="1"/></svg>')`;
const tick = `url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><path d="M2 8 L8 2 M2 2 L8 8" stroke="${REDLINE}" stroke-width="1.6" stroke-linecap="round"/></svg>')`;

const paperLook = EditorView.theme({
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
  // Focus shows as a blue rule between the line numbers and the text.
  "&.cm-focused .cm-gutters": { borderRightColor: "var(--blue)" },
  "&.cm-focused .cm-cursor": { borderLeftColor: "var(--graphite)" },
  ".cm-selectionBackground, &.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground":
    { backgroundColor: "color-mix(in srgb, var(--blue) 22%, transparent)" },
  ".cm-lintRange-error": { backgroundImage: squiggle, paddingBottom: "1px" },
  ".cm-lint-marker": { width: "10px", height: "10px" },
  ".cm-lint-marker-error": { content: tick },
  ".cm-gutter-lint": { width: "14px" },
  ".cm-tooltip": {
    border: "1px solid var(--lead)",
    borderRadius: "var(--radius)",
    backgroundColor: "var(--paper)",
    fontFamily: "var(--ui)",
    fontSize: "var(--small)",
  },
  ".cm-diagnostic-error": { borderLeft: "3px solid var(--redline)" },
  ".cm-matchingBracket, &.cm-focused .cm-matchingBracket": {
    backgroundColor: "transparent",
    outline: "1px solid var(--blue)",
  },
});

export interface EditorOptions {
  doc?: string;
  /** Runs after every document change, with the whole text. */
  onChange?: (text: string) => void;
  extensions?: Extension[];
}

/** Mount the editor in `parent`. `onChange(text)` runs after every document change. */
export function createEditor(
  parent: HTMLElement,
  { doc = "", onChange = () => {}, extensions = [] }: EditorOptions = {},
): EditorView {
  return new EditorView({
    parent,
    state: EditorState.create({
      doc,
      extensions: [
        lineNumbers(),
        lintGutter(),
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
        paperLook,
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
export function replaceSource(view: EditorView, text: string): void {
  view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: text } });
}

/** Offset of a 1-based line and 1-based column, clamped to the document. */
export function offsetAt(state: EditorState, line: number, col: number): number {
  const l = state.doc.line(Math.min(Math.max(line, 1), state.doc.lines));
  return Math.min(l.from + Math.max(col - 1, 0), l.to);
}

/** Put the cursor at a 1-based line and column, scrolled into view. */
export function moveCursor(view: EditorView, line: number, col: number): void {
  const pos = offsetAt(view.state, line, col);
  view.dispatch({ selection: { anchor: pos }, scrollIntoView: true });
  view.focus();
}

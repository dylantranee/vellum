// The source editor, shared by the playground and the landing hero: CodeMirror 6 with line numbers, bracket and quote pairing,
// two-space indentation on Tab and grammar-driven highlighting.
import { EditorState, type Extension } from "@codemirror/state";
import {
  EditorView,
  drawSelection,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { bracketMatching, indentUnit } from "@codemirror/language";
import { closeBrackets, closeBracketsKeymap } from "@codemirror/autocomplete";
import { lintGutter } from "@codemirror/lint";
import { utf16Offset } from "../core/columns.ts";
import { grammarHighlighting } from "./highlight.ts";
import "./code.css";

// Every colour is a custom property from tokens.css, so a page restyles the editor
// by its own CSS, never by editing this file. Errors get a wavy underline in --danger,
// notes a dotted one in the same colour.
const DOTTED_WAVE =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='6' height='4'%3E" +
  "%3Cpath d='M0 3 L1.5 1 L3 3 L4.5 1 L6 3' fill='none' stroke='%23000' stroke-width='1.1' stroke-dasharray='1.4 1.4'/%3E%3C/svg%3E\")";
const look = EditorView.theme({
  "&": { height: "100%", backgroundColor: "transparent", color: "var(--code-ink)" },
  ".cm-scroller": {
    fontFamily: "var(--font-mono)", fontSize: "12.5px", lineHeight: "21px",
    fontVariantLigatures: "none",
  },
  ".cm-content": { padding: "12px 0", caretColor: "var(--ink)" },
  // Opaque, so text scrolled sideways does not show through the sticky gutter.
  ".cm-gutters": { backgroundColor: "var(--white)", color: "var(--code-line-number)", border: "none" },
  ".cm-lineNumbers .cm-gutterElement": { padding: "0 10px 0 14px", fontVariantNumeric: "tabular-nums" },
  "&.cm-focused": { outline: "none" },
  "&.cm-focused .cm-cursor": { borderLeftColor: "var(--ink)" },
  ".cm-selectionBackground, &.cm-focused > .cm-scroller > .cm-selectionLayer .cm-selectionBackground":
    { backgroundColor: "color-mix(in srgb, var(--accent) 22%, transparent)" },
  ".cm-lintRange-error": {
    backgroundImage: "none",
    textDecoration: "underline wavy var(--danger)",
    textUnderlineOffset: "3px",
  },
  ".cm-lintRange-info": { backgroundImage: "none", position: "relative" },
  ".cm-lintRange-info::after": {
    content: '""',
    position: "absolute",
    left: "0",
    right: "0",
    bottom: "-3px",
    height: "4px",
    backgroundColor: "var(--danger)",
    mask: `${DOTTED_WAVE} repeat-x`,
    WebkitMask: `${DOTTED_WAVE} repeat-x`,
    pointerEvents: "none",
  },
  ".cm-lint-marker": { width: "8px", height: "8px" },
  ".cm-lint-marker-error": { content: "normal", borderRadius: "50%", backgroundColor: "var(--danger)" },
  ".cm-gutter-lint": { width: "14px" },
  ".cm-tooltip": {
    border: "none",
    borderRadius: "12px",
    backgroundColor: "var(--white)",
    boxShadow: "var(--shadow-menu)",
    fontFamily: "var(--font-ui)",
    fontSize: "13px",
  },
  ".cm-diagnostic-error": { borderLeft: "3px solid var(--danger)" },
  ".cm-diagnostic-info": { borderLeft: "3px solid var(--accent)" },
  ".cm-diagnostic-suggestion": { display: "block", color: "var(--muted)" },
  ".cm-matchingBracket, &.cm-focused .cm-matchingBracket": {
    backgroundColor: "transparent",
    outline: "1px solid var(--accent)",
  },
});

export interface EditorOptions {
  doc?: string;
  /** Runs after every document change, with the whole text. */
  onChange?: (text: string) => void;
  extensions?: Extension[];
  /** Wrap long lines instead of scrolling sideways (phones). */
  lineWrapping?: boolean;
  /** The editor's accessible name. */
  label?: string;
  /** Show a gutter of lint dots beside the line numbers. */
  lintGutter?: boolean;
}

export function createEditor(
  parent: HTMLElement,
  { doc = "", onChange = () => {}, extensions = [], lineWrapping = false, label = "Diagram source", lintGutter: withLintGutter = true }: EditorOptions = {},
): EditorView {
  return new EditorView({
    parent,
    state: EditorState.create({
      doc,
      extensions: [
        lineNumbers(),
        ...(withLintGutter ? [lintGutter({ markerFilter: (ds) => ds.filter((d) => d.severity !== "info") })] : []),
        history(),
        drawSelection(),
        bracketMatching(),
        closeBrackets(),
        indentUnit.of("  "),
        EditorState.tabSize.of(2),
        keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, indentWithTab]),
        grammarHighlighting,
        look,
        ...(lineWrapping ? [EditorView.lineWrapping] : []),
        EditorView.contentAttributes.of({ "aria-label": label }),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) onChange(update.state.doc.toString());
        }),
        ...extensions,
      ],
    }),
  });
}

/** Offset of a 1-based line and 1-based code-point column, clamped to the document. */
export function offsetAt(state: EditorState, line: number, col: number): number {
  const l = state.doc.line(Math.min(Math.max(line, 1), state.doc.lines));
  return l.from + utf16Offset(l.text, col);
}

/** Put the cursor at a 1-based line and column, scrolled into view. */
export function moveCursor(view: EditorView, line: number, col: number): void {
  const pos = offsetAt(view.state, line, col);
  view.dispatch({ selection: { anchor: pos }, scrollIntoView: true });
  view.focus();
}

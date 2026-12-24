// The source editor, shared by the playground and the landing hero: CodeMirror 6 with line numbers, bracket and quote pairing,
// two spaces on Tab and grammar-driven highlighting, then folding, guides
// and completion once the language reference arrives.
import { Compartment, EditorState, StateEffect, type Extension } from "@codemirror/state";
import {
  EditorView,
  drawSelection,
  gutter,
  GutterMarker,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { defaultKeymap, history, historyKeymap } from "@codemirror/commands";
import { bracketMatching, indentUnit } from "@codemirror/language";
import { closeBrackets, closeBracketsKeymap } from "@codemirror/autocomplete";
import { utf16Offset } from "../core/columns.ts";
import { grammarHighlighting } from "./highlight.ts";
import { lineComments } from "./comments.ts";
import { errorLineNumbers } from "./errorlines.ts";
import { structure } from "./structure.ts";
import { assist } from "./assist.ts";
import { fetchLanguage } from "./api.ts";
import { tabKey } from "./indent.ts";
import "./code.css";
import "./editor.css";

// Every colour is a custom property from tokens.css, so a page restyles the editor
// by its own CSS, never by editing this file.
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
  ".cm-lintRange-error, .cm-lintRange-info": {
    backgroundImage: "none",
    textDecoration: "underline wavy var(--danger)",
    textUnderlineOffset: "3px",
  },
  ".cm-lintRange-warning": {
    backgroundImage: "none",
    textDecoration: "underline wavy var(--warning)",
    textUnderlineOffset: "3px",
  },
  ".cm-tooltip": {
    border: "none",
    borderRadius: "12px",
    backgroundColor: "var(--white)",
    boxShadow: "var(--shadow-menu)",
    fontFamily: "var(--font-ui)",
    fontSize: "13px",
  },
  ".cm-diagnostic-error": { borderLeft: "3px solid var(--danger)" },
  ".cm-diagnostic-warning": { borderLeft: "3px solid var(--warning)" },
  ".cm-diagnostic-info": { borderLeft: "3px solid var(--accent)" },
  ".cm-diagnostic-suggestion": { display: "block", color: "var(--muted)" },
  ".cm-matchingBracket, &.cm-focused .cm-matchingBracket": {
    backgroundColor: "transparent",
    outline: "1px solid var(--accent)",
  },
});

export interface EditorOptions {
  doc?: string;
  /** Gets the whole text. */
  onChange?: (text: string) => void;
  extensions?: Extension[];
  lineWrapping?: boolean;
  /** The accessible name. */
  label?: string;
  /** "line" in the declaration tooltip's "line 15". */
  lineWord?: string;
}

/** Keeps the code from shifting when folding arrives with GET /language. */
class Blank extends GutterMarker {
  toDOM(): Node {
    return document.createElement("span");
  }
}
const foldColumn = gutter({ class: "cm-foldGutter", initialSpacer: () => new Blank() });

export function createEditor(
  parent: HTMLElement,
  { doc = "", onChange = () => {}, extensions = [], lineWrapping = false, label = "Diagram source", lineWord = "" }: EditorOptions = {},
): EditorView {
  const structureSlot = new Compartment();
  const view = new EditorView({
    parent,
    state: EditorState.create({
      doc,
      extensions: [
        lineNumbers(),
        errorLineNumbers,
        structureSlot.of(foldColumn),
        history(),
        drawSelection(),
        bracketMatching(),
        closeBrackets(),
        indentUnit.of("  "),
        EditorState.tabSize.of(2),
        lineComments,
        keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, tabKey]),
        grammarHighlighting,
        look,
        ...(lineWrapping ? [EditorView.lineWrapping] : []),
        EditorView.contentAttributes.of({ "aria-label": label }),
        EditorView.editorAttributes.of({ class: "vellum-editor" }),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) onChange(update.state.doc.toString());
        }),
        ...extensions,
      ],
    }),
  });
  // Folding, completion and templates take their words from GET /language, so they
  // join the editor once the reference arrives.
  void fetchLanguage()
    .then((reference) =>
      view.dispatch({
        effects: [
          structureSlot.reconfigure(structure(reference.blocks)),
          StateEffect.appendConfig.of(assist(reference, { lineWord })),
        ],
      }),
    )
    .catch(() => undefined);
  return view;
}

/** 1-based line and code-point column, clamped to the document. */
export function offsetAt(state: EditorState, line: number, col: number): number {
  const l = state.doc.line(Math.min(Math.max(line, 1), state.doc.lines));
  return l.from + utf16Offset(l.text, col);
}

/** `line` and `col` are 1-based. */
export function moveCursor(view: EditorView, line: number, col: number): void {
  const pos = offsetAt(view.state, line, col);
  view.dispatch({ selection: { anchor: pos }, scrollIntoView: true });
  view.focus();
}

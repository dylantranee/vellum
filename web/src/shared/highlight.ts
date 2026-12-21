// Syntax highlighting from the grammar itself: the generated VellumLexer splits the
// document into tokens, and each token is classed by what the lexer says it is.
// No word list lives here, so a new literal in Vellum.g4 highlights after `make gen`.
import { InputStream, Token } from "antlr4";
import { RangeSetBuilder } from "@codemirror/state";
import { Decoration, ViewPlugin, type DecorationSet, type EditorView, type ViewUpdate } from "@codemirror/view";
import VellumLexer from "../generated/VellumLexer.js";

/** A highlighted stretch of the document: [from, to, CSS class]. */
export type Span = [from: number, to: number, cls: string];

const literal = (type: number): string => (VellumLexer.literalNames[type] ?? "").slice(1, -1);
const symbolic = (type: number): string | null => VellumLexer.symbolicNames[type] ?? null;

// A literal made only of letters and hyphens is a keyword (the rule KEYWORDS
// follows in errors.py); any other literal (->, =, braces) is an operator.
const isWord = (text: string): boolean =>
  text.length > 0 && [...text].every((c) => c === "-" || c.toLowerCase() !== c.toUpperCase());

const ID = VellumLexer.symbolicNames.indexOf("ID");
const EQUALS = VellumLexer.literalNames.indexOf("'='");

const marks = new Map<string, Decoration>();
const mark = (cls: string): Decoration => {
  let m = marks.get(cls);
  if (!m) {
    m = Decoration.mark({ class: cls });
    marks.set(cls, m);
  }
  return m;
};

function classOf(token: Token, next: Token | undefined): string | null {
  const word = literal(token.type);
  const named = token.type === ID || isWord(word);
  // Any name before "=" is an attribute, whether the grammar spells it (gap) or not (desc).
  if (named && next?.type === EQUALS) return "tok-attribute";
  if (word) return isWord(word) ? "tok-keyword" : "tok-operator";
  const name = symbolic(token.type);
  return name ? `tok-${name.toLowerCase().replaceAll("_", "-")}` : null;
}

/** Lex `text` and return [from, to, class] spans in document order. */
export function tokenSpans(text: string): Span[] {
  // decodeToUnicodeCodePoints = false keeps offsets in UTF-16 units, as CodeMirror counts.
  const lexer = new VellumLexer(new InputStream(text, false));
  lexer.removeErrorListeners();
  const tokens = lexer.getAllTokens();
  const onDefault = tokens.filter((t) => t.channel === Token.DEFAULT_CHANNEL);
  const following = new Map(onDefault.map((t, i) => [t, onDefault[i + 1]]));
  const spans: Span[] = [];
  for (const token of tokens) {
    const cls = classOf(token, following.get(token));
    if (cls && token.stop >= token.start) spans.push([token.start, token.stop + 1, cls]);
  }
  return spans;
}

function decorate(view: EditorView): DecorationSet {
  const builder = new RangeSetBuilder<Decoration>();
  for (const [from, to, cls] of tokenSpans(view.state.doc.toString())) {
    builder.add(from, to, mark(cls));
  }
  return builder.finish();
}

export const grammarHighlighting = ViewPlugin.fromClass(
  class {
    decorations: DecorationSet;
    constructor(view: EditorView) {
      this.decorations = decorate(view);
    }
    update(update: ViewUpdate): void {
      if (update.docChanged) this.decorations = decorate(update.view);
    }
  },
  { decorations: (plugin) => plugin.decorations },
);

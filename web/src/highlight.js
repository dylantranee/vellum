// Syntax highlighting from the grammar itself: the generated VellumLexer splits the
// document into tokens, and each token is classed by what the lexer says it is.
// No word list lives here, so a new literal in Vellum.g4 highlights after `make gen`.
import antlr4 from "antlr4";
import { RangeSetBuilder } from "@codemirror/state";
import { Decoration, ViewPlugin } from "@codemirror/view";
import VellumLexer from "./generated/VellumLexer.js";

const literal = (type) => (VellumLexer.literalNames[type] ?? "").slice(1, -1);
const symbolic = (type) => VellumLexer.symbolicNames[type] ?? null;

// A literal made only of letters and hyphens is a keyword (the rule KEYWORDS
// follows in errors.py); any other literal (->, =, braces) is an operator.
const isWord = (text) =>
  text.length > 0 && [...text].every((c) => c === "-" || c.toLowerCase() !== c.toUpperCase());

const ID = VellumLexer.symbolicNames.indexOf("ID");
const EQUALS = VellumLexer.literalNames.indexOf("'='");

const marks = new Map();
const mark = (cls) => {
  if (!marks.has(cls)) marks.set(cls, Decoration.mark({ class: cls }));
  return marks.get(cls);
};

function classOf(token, next) {
  const word = literal(token.type);
  if (word) return isWord(word) ? "tok-keyword" : "tok-operator";
  if (token.type === ID && next?.type === EQUALS) return "tok-attribute";
  const name = symbolic(token.type);
  return name ? `tok-${name.toLowerCase().replaceAll("_", "-")}` : null;
}

/** Lex `text` and return [from, to, class] spans in document order. */
export function tokenSpans(text) {
  // decodeToUnicodeCodePoints = false keeps offsets in UTF-16 units, as CodeMirror counts.
  const lexer = new VellumLexer(new antlr4.InputStream(text, false));
  lexer.removeErrorListeners();
  const tokens = lexer.getAllTokens();
  const onDefault = tokens.filter((t) => t.channel === antlr4.Token.DEFAULT_CHANNEL);
  const following = new Map(onDefault.map((t, i) => [t, onDefault[i + 1]]));
  const spans = [];
  for (const token of tokens) {
    const cls = classOf(token, following.get(token));
    if (cls && token.stop >= token.start) spans.push([token.start, token.stop + 1, cls]);
  }
  return spans;
}

function decorate(view) {
  const builder = new RangeSetBuilder();
  for (const [from, to, cls] of tokenSpans(view.state.doc.toString())) {
    builder.add(from, to, mark(cls));
  }
  return builder.finish();
}

export const grammarHighlighting = ViewPlugin.fromClass(
  class {
    constructor(view) {
      this.decorations = decorate(view);
    }
    update(update) {
      if (update.docChanged) this.decorations = decorate(update.view);
    }
  },
  { decorations: (plugin) => plugin.decorations },
);

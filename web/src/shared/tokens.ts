// The generated VellumLexer's tokens as core/tokens.ts describes them, so the
// pure modules can read the source without depending on ANTLR.
import { InputStream } from "antlr4";
import VellumLexer from "../generated/VellumLexer.js";
import type { Token, TokenKind } from "../core/tokens.ts";

const KINDS: Readonly<Record<string, TokenKind>> = {
  ID: "id",
  STRING: "string",
  NUMBER: "number",
  HEX: "hex",
  AXIS: "axis",
  LINE_COMMENT: "comment",
};

function kindOf(type: number): TokenKind | null {
  if (VellumLexer.literalNames[type]) return "literal";
  return KINDS[VellumLexer.symbolicNames[type] ?? ""] ?? null;
}

/** Every token, comments included; text the lexer cannot read is left out. */
export function lexTokens(text: string): Token[] {
  // decodeToUnicodeCodePoints = false keeps offsets in UTF-16 units, as CodeMirror counts.
  const lexer = new VellumLexer(new InputStream(text, false));
  lexer.removeErrorListeners();
  const tokens: Token[] = [];
  for (const token of lexer.getAllTokens()) {
    const kind = kindOf(token.type);
    if (kind && token.stop >= token.start) {
      tokens.push({ kind, text: token.text, from: token.start, to: token.stop + 1 });
    }
  }
  return tokens;
}

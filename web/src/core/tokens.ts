// Pure: the source's tokens as the generated lexer finds them, in a shape the
// core modules can read without the lexer itself.

export type TokenKind = "literal" | "id" | "string" | "number" | "hex" | "axis" | "comment";

export interface Token {
  kind: TokenKind;
  text: string;
  /** UTF-16 offsets, as CodeMirror counts; `to` is exclusive. */
  from: number;
  to: number;
}

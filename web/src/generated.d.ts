// Types for the ANTLR-generated lexer in generated/, which stays JavaScript and is
// rewritten by `make gen`. Only what the playground uses is declared.
declare module "*/generated/VellumLexer.js" {
  import { Lexer, type CharStream, type InputStream } from "antlr4";

  export default class VellumLexer extends Lexer {
    /** Quoted literal per token type, as the grammar quotes it; null where a token has none. */
    static readonly literalNames: readonly (string | null)[];
    /** Rule name per token type, as named in the grammar; null for implicit literal tokens. */
    static readonly symbolicNames: readonly (string | null)[];
    // The generated constructor takes any char stream; antlr4's InputStream type does
    // not declare that it is one, so both are listed.
    constructor(input: CharStream | InputStream);
  }
}

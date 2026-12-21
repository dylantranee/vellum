// Pure: the status bar's cursor position, as the compiler counts columns.
import { codePointColumn } from "./columns.ts";

/** "Ln 12, Col 18" for a 1-based line and a UTF-16 offset into its text. */
export function cursorLabel(line: number, text: string, offset: number): string {
  return `Ln ${line}, Col ${codePointColumn(text, offset)}`;
}

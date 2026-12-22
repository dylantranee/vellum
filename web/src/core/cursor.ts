import { codePointColumn } from "./columns.ts";

/** `line` is 1-based; `offset` is in UTF-16 units. */
export function cursorLabel(line: number, text: string, offset: number): string {
  return `Ln ${line}, Col ${codePointColumn(text, offset)}`;
}

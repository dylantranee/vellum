// The compiler counts columns in code points; the editor counts UTF-16 units.

/** The UTF-16 offset in `line` of the 1-based code-point column `col`, clamped to the line. */
export function utf16Offset(line: string, col: number): number {
  let offset = 0;
  for (let n = 1; n < col && offset < line.length; n += 1) {
    offset += line.codePointAt(offset)! > 0xffff ? 2 : 1;
  }
  return Math.min(offset, line.length);
}

/**
 * The UTF-16 range in `line` to underline for an error at code-point column `col`:
 * `length` code points, or up to the next space when the length is unknown. An
 * empty range marks the character before it instead.
 */
export function errorSpan(line: string, col: number, length: number | null | undefined): { start: number; end: number } {
  let start = utf16Offset(line, col);
  let end = start;
  if (length != null) end = utf16Offset(line, col + length);
  else while (end < line.length && !" \t".includes(line[end])) end += 1;
  if (end === start) {
    if (start > 0) start -= 1;
    else end = start + 1;
  }
  return { start, end };
}

/** The 1-based code-point column of the UTF-16 `offset` in `line`. */
export function codePointColumn(line: string, offset: number): number {
  return [...line.slice(0, offset)].length + 1;
}

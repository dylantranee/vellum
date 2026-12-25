import type { Block } from "./blocks.ts";

/** The first and last line of a block that spans several. */
export type Span = readonly [first: number, last: number];

/** Null for a blank line. */
export function indentWidth(line: string, tabSize: number): number | null {
  if (line.trim() === "") return null;
  let width = 0;
  for (const ch of line) {
    if (ch === " ") width += 1;
    else if (ch === "\t") width += tabSize - (width % tabSize);
    else break;
  }
  return width;
}

/** The columns of each line's guides: one for every block around it, where the block's
 *  statement starts. A guide never touches the line's text. */
export function guideColumns(indents: readonly (number | null)[], spans: readonly Span[]): number[][] {
  const columns = indents.map((): number[] => []);
  for (const [first, last] of spans) {
    // A declaration broken by hand has its opening brace on an indented line.
    const at = Math.min(indents[first] ?? 0, indents[last] ?? 0);
    for (let n = first + 1; n < last; n += 1) {
      const indent = indents[n];
      if ((indent == null || at < indent) && !columns[n]!.includes(at)) columns[n]!.push(at);
    }
  }
  return columns.map((found) => found.sort((a, b) => a - b));
}

export function guideStyle(columns: readonly number[]): string {
  const line = "linear-gradient(var(--divider), var(--divider))";
  return `background-image: ${columns.map(() => line).join(", ")}; background-position: ${columns
    .map((column) => `calc(${column}ch + 6px) 0`)
    .join(", ")}`;
}

export function blockSpans(source: string, found: readonly Block[]): Span[] {
  const starts = [0];
  for (let i = source.indexOf("\n"); i >= 0; i = source.indexOf("\n", i + 1)) starts.push(i + 1);
  const lineOf = (offset: number): number => {
    let lo = 0;
    let hi = starts.length - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (starts[mid]! <= offset) lo = mid;
      else hi = mid - 1;
    }
    return lo;
  };
  return found
    .map(({ open, close }): Span => [lineOf(open), lineOf(close)])
    .filter(([first, last]) => last > first);
}

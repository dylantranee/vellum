import type { Block } from "./blocks.ts";

const UNIT = 2;

function indentWidth(line: string, tabSize: number): number {
  let width = 0;
  for (const ch of line) {
    if (ch === " ") width += 1;
    else if (ch === "\t") width += tabSize - (width % tabSize);
    else break;
  }
  return width;
}

/** How many indent guides each line gets: lines inside a block get one every two
 *  columns before their text; a blank one gets the fewer of its neighbours', where
 *  the brace closing the block counts one level deeper than its own indentation. */
export function guideCounts(
  lines: readonly string[],
  tabSize = 4,
  inside: readonly boolean[] = lines.map(() => true),
): number[] {
  const levels = lines.map((line) =>
    line.trim() === "" ? null : Math.floor(indentWidth(line, tabSize) / UNIT),
  );
  const below: number[] = new Array(lines.length);
  let next = 0;
  for (let i = lines.length - 1; i >= 0; i -= 1) {
    below[i] = next;
    const level = levels[i];
    if (level !== null && level !== undefined) next = inside[i] ? level : level + 1;
  }
  let above = 0;
  return levels.map((level, i) => {
    if (!inside[i]) {
      if (level !== null) above = 0;
      return 0;
    }
    if (level === null) return Math.min(above, below[i]!);
    above = level;
    return level;
  });
}

export interface BlockLines {
  inside: boolean[];
  opens: boolean[];
}

export function blockLines(_source: string, _found: readonly Block[]): BlockLines {
  throw new Error("not yet");
}

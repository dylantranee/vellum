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

/** How many indent guides each line gets: one every two columns before its text;
 *  a blank line gets the fewer of its nearest non-blank neighbours'. */
export function guideCounts(lines: readonly string[], tabSize = 4): number[] {
  const counts = lines.map((line) =>
    line.trim() === "" ? null : Math.floor(indentWidth(line, tabSize) / UNIT),
  );
  const below: number[] = new Array(counts.length);
  let next = 0;
  for (let i = counts.length - 1; i >= 0; i -= 1) {
    below[i] = next;
    if (counts[i] !== null) next = counts[i]!;
  }
  let above = 0;
  return counts.map((count, i) => {
    if (count === null) return Math.min(above, below[i]!);
    above = count;
    return count;
  });
}

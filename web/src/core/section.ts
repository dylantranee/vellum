export interface SectionView {
  /** The headings' tops, from the top of the window. */
  tops: readonly number[];
  /** How far down the window a heading counts as reached. */
  line: number;
  atEnd: boolean;
  /** The section last picked in the contents, until the reader scrolls. */
  chosen: number | null;
}

/** The index of the section being read, -1 when there is none. */
export function currentSection({ tops, line, atEnd, chosen }: SectionView): number {
  if (chosen !== null) return chosen;
  // The last sections may be too short to ever reach the line.
  if (atEnd) return tops.length - 1;
  const reached = tops.findLastIndex((top) => top <= line);
  return Math.max(reached, Math.min(0, tops.length - 1));
}

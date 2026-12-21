// The hero's typing schedule: when each source line and each part of the drawing
// appears in the 14 s CSS loop. Pure, so node --test runs it (web/test/typing.test.ts).

export interface TypingSchedule {
  /** Seconds into the loop at which each line of the source appears. */
  lines: number[];
  /** Element id (a node's or boundary's data-id) to the second it appears. */
  elements: Record<string, number>;
  /** "from->to" (an edge label's data-edge) to the second it appears. */
  edges: Record<string, number>;
}

export function typingSchedule(_source: string): TypingSchedule {
  return { lines: [], elements: {}, edges: {} };
}

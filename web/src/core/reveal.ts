// Pure: when each landing item and each part of an example drawing comes in
// (docs/design.md, "Landing page", motion E3 and S3). node --test runs it.

/** Items that enter together come in this far apart, in page order. */
export const STAGGER_MS = 70;

export function staggerDelays(_count: number, _step: number = STAGGER_MS): number[] {
  throw new Error("not yet");
}

/** Milliseconds after a drawing starts playing at which each of its parts comes in. */
export interface PlaySchedule {
  boundary: number;
  boxes: number[];
  edges: number[];
  labels: number[];
}

export function playSchedule(_boxes: number, _edges: readonly string[], _labels: readonly string[]): PlaySchedule {
  throw new Error("not yet");
}

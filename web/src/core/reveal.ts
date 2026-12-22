// Pure: when each landing item and each part of an example drawing comes in
// (docs/design.md, "Landing page", motion E3 and S3). node --test runs it.

/** Items that enter together come in this far apart, in page order. */
export const STAGGER_MS = 70;

export function staggerDelays(count: number, step: number = STAGGER_MS): number[] {
  return Array.from({ length: count }, (_, i) => i * step);
}

/** Milliseconds after a drawing starts playing at which each of its parts comes in. */
export interface PlaySchedule {
  boundary: number;
  boxes: number[];
  edges: number[];
  labels: number[];
}

const BEAT_MS = 120;
const BOX_MS = 70;
const EDGE_MS = 60;
const LABEL_AFTER_MS = 80;

/** Edges and labels are given by their "from->to" key; an arrow drawn in several paths shares one time. */
export function playSchedule(boxes: number, edges: readonly string[], labels: readonly string[]): PlaySchedule {
  const boxTimes = Array.from({ length: boxes }, (_, i) => BEAT_MS + i * BOX_MS);
  let t = BEAT_MS + boxes * BOX_MS + BEAT_MS;
  const edgeTimes = new Map<string, number>();
  for (const key of edges) {
    if (edgeTimes.has(key)) continue;
    edgeTimes.set(key, t);
    t += EDGE_MS;
  }
  return {
    boundary: 0,
    boxes: boxTimes,
    edges: edges.map((key) => edgeTimes.get(key) ?? t),
    labels: labels.map((key) => {
      const at = edgeTimes.get(key);
      return at === undefined ? t : at + LABEL_AFTER_MS;
    }),
  };
}

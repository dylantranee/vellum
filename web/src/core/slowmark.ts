// Pure: the playground's slow-render mark (docs/design.md, L5 with L7). The old
// drawing stays while a new one renders; the mark shows only if the newest
// render is still running SLOW_AFTER_MS after renders began, and goes when it ends.

export const SLOW_AFTER_MS = 400;

export interface Timer {
  set(run: () => void, ms: number): unknown;
  clear(handle: unknown): void;
}

export interface SlowMark {
  /** A render began; returns its token. */
  start(): number;
  /** The render with this token ended; only the newest one's end counts. */
  finish(token: number): void;
}

export function createSlowMark(
  _show: (on: boolean) => void,
  _delayMs: number = SLOW_AFTER_MS,
  _timer?: Timer,
): SlowMark {
  throw new Error("not yet");
}

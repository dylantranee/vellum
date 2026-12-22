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

const realTimer: Timer = {
  set: (run, ms) => setTimeout(run, ms),
  clear: (handle) => clearTimeout(handle as ReturnType<typeof setTimeout>),
};

export function createSlowMark(
  show: (on: boolean) => void,
  delayMs: number = SLOW_AFTER_MS,
  timer: Timer = realTimer,
): SlowMark {
  let newest = 0;
  let waiting: unknown;
  let shown = false;
  return {
    start() {
      if (waiting === undefined && !shown) {
        waiting = timer.set(() => {
          waiting = undefined;
          shown = true;
          show(true);
        }, delayMs);
      }
      return ++newest;
    },
    finish(token) {
      if (token !== newest) return;
      if (waiting !== undefined) timer.clear(waiting);
      waiting = undefined;
      if (shown) {
        shown = false;
        show(false);
      }
    },
  };
}

// Pure: an error on the line being typed waits until the cursor leaves the line or
// typing pauses for HOLD_MS, since most half-typed lines are errors (docs/design.md,
// "Playground"). Once shown there, it stays shown until the line is right. A warning also
// waits on the line above, since an arrow often makes that one right.
import { realTimer, type Timer } from "./slowmark.ts";

export const HOLD_MS = 1500;

export interface TypingHold {
  typed(): void;
  /** The source was replaced, not typed: nothing waits. */
  replaced(): void;
  /** Those of `errors` to show now, or null when all of them wait. `cursor` is null without focus. */
  sort<E extends { line: number }>(errors: E[], cursor: number | null): E[] | null;
  /** The cursor is on another line, or has gone, without an edit. */
  moved(cursor: number | null): void;
}

/** `release` shows every error of the last `sort`. `above` more lines count as being typed. */
export function createTypingHold(
  release: () => void,
  above = 0,
  timer: Timer = realTimer,
  now: () => number = Date.now,
): TypingHold {
  let typedAt: number | null = null;
  let held: number | null = null;
  let shown: number | null = null;
  let waiting: unknown;

  const drop = (): void => {
    if (waiting !== undefined) timer.clear(waiting);
    waiting = undefined;
    held = null;
  };
  const letGo = (): void => {
    shown = held;
    drop();
    release();
  };

  return {
    typed() {
      typedAt = now();
      drop();
    },
    replaced() {
      typedAt = null;
      shown = null;
      drop();
    },
    sort(errors, cursor) {
      drop();
      const others = errors.filter((e) => cursor === null || e.line > cursor || e.line < cursor - above);
      if (others.length === errors.length) {
        shown = null;
        return errors;
      }
      const left = typedAt === null || shown === cursor ? 0 : typedAt + HOLD_MS - now();
      if (left <= 0) {
        shown = cursor;
        return errors;
      }
      held = cursor;
      waiting = timer.set(letGo, left);
      return others.length ? others : null;
    },
    moved(cursor) {
      if (held !== null && cursor !== held) letGo();
      if (cursor !== shown) shown = null;
    },
  };
}

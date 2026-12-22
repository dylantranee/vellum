// The playground's slow-render mark (docs/design.md, L5 with L7): it shows only
// when the newest render is still running 400 ms after renders began, and goes
// when that render ends. Fast renders never show it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { createSlowMark, type Timer } from "../src/core/slowmark.ts";

function fakeClock(): Timer & { advance(ms: number): void } {
  let now = 0;
  let next = 0;
  const due = new Map<number, { at: number; run: () => void }>();
  return {
    set(run, ms) {
      due.set(++next, { at: now + ms, run });
      return next;
    },
    clear(handle) {
      due.delete(handle as number);
    },
    advance(ms) {
      now += ms;
      for (const [id, t] of [...due].sort((a, b) => a[1].at - b[1].at)) {
        if (t.at > now) continue;
        due.delete(id);
        t.run();
      }
    },
  };
}

function setup(): { clock: ReturnType<typeof fakeClock>; shows: boolean[]; mark: ReturnType<typeof createSlowMark> } {
  const clock = fakeClock();
  const shows: boolean[] = [];
  const mark = createSlowMark((on) => shows.push(on), 400, clock);
  return { clock, shows, mark };
}

test("a render that ends within 400 ms never shows the mark", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  const t = mark.start();
  clock.advance(399);
  mark.finish(t);
  clock.advance(1000);
  assert.deepEqual(shows, []);
});

test("a render still running at 400 ms shows the mark until it ends", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  const t = mark.start();
  clock.advance(399);
  assert.deepEqual(shows, []);
  clock.advance(1);
  assert.deepEqual(shows, [true]);
  mark.finish(t);
  assert.deepEqual(shows, [true, false]);
});

test("a newer render keeps the mark until the newer one ends", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  const first = mark.start();
  clock.advance(500);
  const second = mark.start();
  mark.finish(first);
  assert.deepEqual(shows, [true]);
  mark.finish(second);
  assert.deepEqual(shows, [true, false]);
});

test("a newer render does not restart the wait", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  mark.start();
  clock.advance(300);
  mark.start();
  clock.advance(100);
  assert.deepEqual(shows, [true]);
});

test("an overtaken render ending early does not cancel the wait for the newer one", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  const first = mark.start();
  clock.advance(100);
  mark.start();
  mark.finish(first);
  clock.advance(300);
  assert.deepEqual(shows, [true]);
});

test("after a slow render ends, the next render waits 400 ms again", { todo: "red" }, () => {
  const { clock, shows, mark } = setup();
  const first = mark.start();
  clock.advance(400);
  mark.finish(first);
  const second = mark.start();
  clock.advance(399);
  mark.finish(second);
  clock.advance(1000);
  assert.deepEqual(shows, [true, false]);
});

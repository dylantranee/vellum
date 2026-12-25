// An error on the line being typed waits (docs/design.md, "Playground").
import { test } from "node:test";
import assert from "node:assert/strict";
import { createTypingHold } from "../src/core/typinghold.ts";

function setup(above = 0) {
  let now = 0;
  let due: { at: number; run: () => void } | undefined;
  let released = 0;
  const timer = {
    set: (run: () => void, ms: number) => (due = { at: now + ms, run }),
    clear: () => (due = undefined),
  };
  const hold = createTypingHold(() => released++, above, timer, () => now);
  const advance = (ms: number): void => {
    now += ms;
    if (due && due.at <= now) {
      const { run } = due;
      due = undefined;
      run();
    }
  };
  return { hold, advance, released: () => released };
}

const on = (...lines: number[]): { line: number }[] => lines.map((line) => ({ line }));

test("an error on the line being typed waits until typing has paused for 1.5 s", () => {
  const { hold, advance, released } = setup();
  hold.typed();
  advance(300);
  assert.equal(hold.sort(on(4), 4), null);
  advance(1199);
  assert.equal(released(), 0);
  advance(1);
  assert.equal(released(), 1);
});

test("typing on starts the wait again", () => {
  const { hold, advance, released } = setup();
  hold.typed();
  advance(300);
  hold.sort(on(4), 4);
  advance(1000);
  hold.typed();
  advance(1000);
  assert.equal(released(), 0);
});

test("an error on another line shows at once, without the one that waits", () => {
  const { hold } = setup();
  hold.typed();
  assert.deepEqual(hold.sort(on(2, 4), 4), on(2));
  assert.deepEqual(hold.sort(on(2), 4), on(2));
});

test("leaving the line shows it, once", () => {
  const { hold, advance, released } = setup();
  hold.typed();
  hold.sort(on(4), 4);
  hold.moved(4);
  assert.equal(released(), 0);
  hold.moved(5);
  assert.equal(released(), 1);
  advance(5000);
  assert.equal(released(), 1);
});

test("so does leaving the editor", () => {
  const { hold, released } = setup();
  hold.typed();
  hold.sort(on(4), 4);
  hold.moved(null);
  assert.equal(released(), 1);
});

test("once shown it stays shown while the line is still wrong, and waits again after it was right", () => {
  const { hold, advance } = setup();
  hold.typed();
  hold.sort(on(4), 4);
  advance(1500);
  hold.typed();
  assert.deepEqual(hold.sort(on(4), 4), on(4));
  hold.typed();
  hold.sort([], 4);
  hold.typed();
  assert.equal(hold.sort(on(4), 4), null);
});

test("coming back to a line does not bring its shown state back", () => {
  const { hold, advance } = setup();
  hold.typed();
  hold.sort(on(4), 4);
  advance(1500);
  hold.moved(7);
  hold.moved(4);
  hold.typed();
  assert.equal(hold.sort(on(4), 4), null);
});

test("nothing waits in a source that was opened, or without focus", () => {
  const { hold } = setup();
  assert.deepEqual(hold.sort(on(1), 1), on(1));
  hold.typed();
  assert.deepEqual(hold.sort(on(1), null), on(1));
  hold.replaced();
  assert.deepEqual(hold.sort(on(1), 1), on(1));
});

test("with a line above, a problem there waits too, but not two lines up", () => {
  const { hold, advance, released } = setup(1);
  hold.typed();
  assert.equal(hold.sort(on(3), 4), null);
  assert.deepEqual(hold.sort(on(2), 4), on(2));
  hold.sort(on(3), 4);
  advance(1500);
  assert.equal(released(), 1);
});

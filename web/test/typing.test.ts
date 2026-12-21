// The hero's typing intro (docs/design.md, "Motion"): the source types in line by
// line, and each box appears as its statement finishes. Expected times are worked
// by hand from the rule in src/landing/typing.ts: each statement or closing brace
// takes 0.5 s, a blank line 0.25 s, a continuation line shares its statement's
// time, and a drawing part appears 0.3 s after its statement starts.
import { test } from "node:test";
import assert from "node:assert/strict";
import { typingSchedule } from "../src/landing/typing.ts";

const HERO = `person reader "Reader"

system mangahub "MangaHub" {
  container tui "TUI client"
      shape=browser right-of reader gap=200
  container backend "Backend"
      shape=terminal right-of tui gap=200
  container db "backend.db"
      shape=database below backend gap=80
}

reader  -> tui     "Uses"
tui     -> backend "Calls the API"
backend -> db      "Reads and writes"
`;

test("each line starts when the one before it finishes; continuations share their statement's time", { todo: "red" }, () => {
  assert.deepEqual(typingSchedule(HERO).lines, [
    0, 0.5, 0.75, 1.25, 1.25, 1.75, 1.75, 2.25, 2.25, 2.75, 3.25, 3.5, 4, 4.5,
  ]);
});

test("each element appears just after its statement", { todo: "red" }, () => {
  assert.deepEqual(typingSchedule(HERO).elements, {
    reader: 0.3,
    mangahub: 1.05,
    tui: 1.55,
    backend: 2.05,
    db: 2.55,
  });
});

test("each relationship appears just after its line, keyed as the SVG's data-edge", { todo: "red" }, () => {
  assert.deepEqual(typingSchedule(HERO).edges, {
    "reader->tui": 3.8,
    "tui->backend": 4.3,
    "backend->db": 4.8,
  });
});

test("a trailing newline adds no line, and an empty source has no schedule", { todo: "red" }, () => {
  assert.equal(typingSchedule('person a "A"\n').lines.length, 1);
  assert.deepEqual(typingSchedule(""), { lines: [0], elements: {}, edges: {} });
});

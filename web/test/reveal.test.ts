// Landing motion E3 and S3 (docs/design.md, "Landing page"): items entering
// together come in 70 ms apart; an example drawing plays its boundary, then each
// box 70 ms apart, then its arrows with their labels.
import { test } from "node:test";
import assert from "node:assert/strict";
import { playSchedule, staggerDelays } from "../src/core/reveal.ts";

test("items that enter together come in 70 ms apart in page order", { todo: "red" }, () => {
  assert.deepEqual(staggerDelays(4), [0, 70, 140, 210]);
});

test("a single item comes in at once", { todo: "red" }, () => {
  assert.deepEqual(staggerDelays(1), [0]);
  assert.deepEqual(staggerDelays(0), []);
});

test("the boundary comes first, then each box 70 ms apart after a 120 ms beat", { todo: "red" }, () => {
  const plan = playSchedule(3, [], []);
  assert.equal(plan.boundary, 0);
  assert.deepEqual(plan.boxes, [120, 190, 260]);
});

test("arrows follow the boxes after a beat, 60 ms apart, and paths of one arrow share a time", { todo: "red" }, () => {
  const plan = playSchedule(3, ["a->b", "a->b", "b->c"], []);
  assert.deepEqual(plan.edges, [450, 450, 510]);
});

test("a label comes 80 ms after its arrow; one without an arrow comes after them all", { todo: "red" }, () => {
  const plan = playSchedule(3, ["a->b", "b->c"], ["b->c", "a->b", "x->y"]);
  assert.deepEqual(plan.labels, [590, 530, 570]);
});

test("a drawing with no boxes or arrows still starts with its boundary", { todo: "red" }, () => {
  assert.deepEqual(playSchedule(0, [], []), { boundary: 0, boxes: [], edges: [], labels: [] });
});

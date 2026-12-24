// The playground's states (docs/design.md, "Playground", States): a compile
// outcome decides body[data-view], whether Export works, the red dot on Code and
// whether the last good drawing is dimmed. Expected values come from design.md.
import { test } from "node:test";
import assert from "node:assert/strict";
import { INITIAL_VIEW, isDrawn, nextView, type Outcome, type ViewState } from "../src/core/viewstate.ts";

const run = (...outcomes: Outcome[]): ViewState => outcomes.reduce(nextView, INITIAL_VIEW);
const DRAWING: Outcome = { kind: "drawing", drawn: true };
const EMPTY: Outcome = { kind: "drawing", drawn: false };
const OFFLINE: Outcome = { kind: "offline" };
const errors = (count: number): Outcome => ({ kind: "error", count });

test("before the first compile there is nothing to export", () => {
  assert.equal(INITIAL_VIEW.exportEnabled, false);
  assert.equal(INITIAL_VIEW.codeDot, null);
});

test("a drawing shows bright, with Export and no dot", () => {
  const state = run(DRAWING);
  assert.equal(state.view, "drawing");
  assert.equal(state.exportEnabled, true);
  assert.equal(state.codeDot, null);
  assert.equal(state.drawingDimmed, false);
});

test("nothing to draw is the empty state, with Export disabled", () => {
  const state = run(DRAWING, EMPTY);
  assert.equal(state.view, "empty");
  assert.equal(state.exportEnabled, false);
  assert.equal(state.hasDrawing, false);
  assert.equal(state.codeDot, null);
});

test("an error keeps the last good drawing, dimmed, and puts a red dot on Code", () => {
  const state = run(DRAWING, errors(1));
  assert.equal(state.view, "error");
  assert.equal(state.drawingDimmed, true);
  assert.equal(state.exportEnabled, true);
  assert.equal(state.codeDot, "error");
});

test("an error with no good drawing yet has nothing to dim or export", () => {
  const state = run(errors(2));
  assert.equal(state.view, "error");
  assert.equal(state.drawingDimmed, false);
  assert.equal(state.exportEnabled, false);
  assert.equal(run(EMPTY, errors(1)).exportEnabled, false);
});

test("an unreachable server dims the drawing and marks Code", () => {
  const state = run(DRAWING, OFFLINE);
  assert.equal(state.view, "offline");
  assert.equal(state.drawingDimmed, true);
  assert.equal(state.exportEnabled, true);
  assert.equal(state.codeDot, "offline");
});

test("the next good compile clears the error and the dot", () => {
  const state = run(DRAWING, errors(1), OFFLINE, DRAWING);
  assert.equal(state.view, "drawing");
  assert.equal(state.codeDot, null);
  assert.equal(state.drawingDimmed, false);
  assert.equal(state.errorCount, 0);
});

test("only a change in the error count is announced", () => {
  assert.equal(run(errors(1)).announce, "1 problem");
  assert.equal(run(errors(1), errors(1)).announce, null);
  assert.equal(run(errors(1), errors(2)).announce, "2 problems");
  assert.equal(run(errors(2), DRAWING).announce, "");
  assert.equal(run(DRAWING, DRAWING).announce, null);
  // The server being down says nothing about the errors.
  assert.equal(run(errors(1), OFFLINE).announce, null);
  assert.equal(run(errors(1), OFFLINE).errorCount, 1);
  assert.equal(run(errors(1), OFFLINE, errors(1)).announce, null);
});

test("warnings are counted and announced like errors, without the dot", () => {
  const warned = (warnings: number): Outcome => ({ kind: "drawing", drawn: true, warnings });
  assert.equal(run(warned(2)).announce, "2 warnings");
  assert.equal(run(warned(2)).codeDot, null);
  assert.equal(run(warned(2), warned(2)).announce, null);
  assert.equal(run(warned(2), OFFLINE).warningCount, 2);
  assert.equal(run(warned(2), errors(2)).announce, "2 problems");
  assert.equal(run(warned(2), errors(2)).warningCount, 0);
  assert.equal(run(warned(2), DRAWING).announce, "");
});

test("a drawing is empty when it has no people, systems, containers or components", () => {
  assert.equal(isDrawn({ people: 0, systems: 0, containers: 0, relationships: 0 }), false);
  assert.equal(isDrawn({ people: 1, systems: 0, containers: 0, relationships: 0 }), true);
  assert.equal(isDrawn({ people: 0, systems: 0, containers: 7, relationships: 0 }), true);
  assert.equal(isDrawn({ people: 0, systems: 1, containers: 0, relationships: 0 }), true);
  assert.equal(isDrawn({ people: 0, systems: 0, containers: 0, components: 1, relationships: 0 }), true);
});

test("opening another drawing changes only what depends on it", () => {
  const switched = (drawn: boolean): Outcome => ({ kind: "switched", drawn });

  assert.deepEqual(run(DRAWING, switched(true)), run(DRAWING, DRAWING));
  assert.equal(run(DRAWING, switched(false)).view, "empty");
  assert.equal(run(DRAWING, switched(false)).exportEnabled, false);
  assert.equal(run(EMPTY, switched(true)).view, "drawing");
});

test("opening another drawing during an error keeps the error, and the drawing dimmed", () => {
  const state = run(DRAWING, errors(2), { kind: "switched", drawn: true });
  assert.equal(state.view, "error");
  assert.equal(state.drawingDimmed, true);
  assert.equal(state.exportEnabled, true);
  assert.equal(state.codeDot, "error");
  assert.equal(state.errorCount, 2);
  assert.equal(state.announce, null);
});

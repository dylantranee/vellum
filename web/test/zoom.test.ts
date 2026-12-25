// Zoom and pan maths of the playground's drawing (docs/design.md, "Playground":
// zoom, pan and Fit; the drawing opens fitted; pinch zooms). Expected values are
// worked by hand; MangaHub's drawing is 1620.3 x 881.04.
import { test } from "node:test";
import assert from "node:assert/strict";
import { clampScale, fitView, needsFit, pinchView, shownPart, zoomAt, MAX_SCALE, MIN_SCALE } from "../src/core/zoom.ts";

const close = (actual: number, expected: number, digits = 2): void =>
  assert.ok(Math.abs(actual - expected) < 10 ** -digits, `${actual} is not about ${expected}`);

const MANGAHUB = { width: 1620.3, height: 881.04 };

test("zoom keeps the drawing point under the cursor in place", () => {
  // Drawing point (100, 50) is under (100, 50) at 100 %; at 200 % it must stay there.
  assert.deepEqual(zoomAt({ scale: 1, x: 0, y: 0 }, 2, { x: 100, y: 50 }), { scale: 2, x: -100, y: -50 });
  // From a panned view: the point under (60, 40) is ((60-20)/0.5, (40-10)/0.5) = (80, 60).
  assert.deepEqual(zoomAt({ scale: 0.5, x: 20, y: 10 }, 1, { x: 60, y: 40 }), { scale: 1, x: -20, y: -20 });
});

test("zoom stays between 10 % and 800 %", () => {
  assert.equal(MIN_SCALE, 0.1);
  assert.equal(MAX_SCALE, 8);
  assert.equal(clampScale(20), 8);
  assert.equal(clampScale(0.01), 0.1);
  assert.equal(clampScale(1.5), 1.5);
  assert.equal(zoomAt({ scale: 4, x: 0, y: 0 }, 40, { x: 0, y: 0 }).scale, 8);
});

test("MangaHub fits a phone held upright at about 22 %", () => {
  // 390 x 844 screen, chrome and padding take 74 above, 84 below and 20 at each side:
  // 350 x 686 is left, and 350 / 1620.3 = 0.2160 is the tighter ratio.
  const view = fitView({ width: 390, height: 844 }, MANGAHUB, { top: 74, right: 20, bottom: 84, left: 20 });
  close(view.scale, 0.216);
  // Centred in what is left: x = 20 + (350 - 350) / 2, y = 74 + (686 - 190.31) / 2.
  close(view.x, 20);
  close(view.y, 321.84, 1);
});

test("MangaHub fits a phone held sideways at about 29 %", () => {
  // 844 x 390 screen, 64 above and 68 below: 804 x 258 left, 258 / 881.04 = 0.2928.
  const view = fitView({ width: 844, height: 390 }, MANGAHUB, { top: 64, right: 20, bottom: 68, left: 20 });
  close(view.scale, 0.2928);
  close(view.y, 64);
});

test("fit shrinks a large drawing but never enlarges a small one past 100 %", () => {
  const none = { top: 0, right: 0, bottom: 0, left: 0 };
  assert.deepEqual(fitView({ width: 1000, height: 1000 }, { width: 100, height: 100 }, none), { scale: 1, x: 450, y: 450 });
});

test("pinching apart zooms about the fingers' midpoint", () => {
  // The fingers go from 100 px apart to 200 px apart around the same midpoint (150, 100):
  // the scale doubles and drawing point (150, 100) stays under the midpoint.
  const view = pinchView(
    { scale: 1, x: 0, y: 0 },
    [{ x: 100, y: 100 }, { x: 200, y: 100 }],
    [{ x: 50, y: 100 }, { x: 250, y: 100 }],
  );
  assert.deepEqual(view, { scale: 2, x: -150, y: -100 });
});

test("moving two fingers together pans without zooming", () => {
  const view = pinchView(
    { scale: 0.5, x: 10, y: 10 },
    [{ x: 100, y: 100 }, { x: 200, y: 100 }],
    [{ x: 130, y: 110 }, { x: 230, y: 110 }],
  );
  assert.deepEqual(view, { scale: 0.5, x: 40, y: 20 });
});

const SCREEN = { width: 1000, height: 600 };
const EDGES = { top: 50, right: 50, bottom: 50, left: 50 };

test("the part that shows is that of the side which shows less", () => {
  const drawing = { width: 900, height: 500 };
  assert.equal(shownPart(fitView(SCREEN, drawing, EDGES), SCREEN, drawing, EDGES), 1);
  // Twice as large from the same corner: 900 of 1800 wide, 500 of 1000 high.
  assert.equal(shownPart({ scale: 2, x: 50, y: 50 }, SCREEN, drawing, EDGES), 0.5);
  // 90 of its 900 are left of the edge.
  close(shownPart({ scale: 1, x: -40, y: 50 }, SCREEN, drawing, EDGES), 0.9);
  assert.equal(shownPart({ scale: 1, x: 2000, y: 50 }, SCREEN, drawing, EDGES), 0);
});

test("an edit that takes a whole drawing out of sight fits it, also after a small scroll", () => {
  assert.equal(needsFit(1, 0.7), true);
  assert.equal(needsFit(0.93, 0.8), true);
});

test("an edit leaves the view alone when all still shows, nothing changed or a part was in view", () => {
  assert.equal(needsFit(1, 1), false);
  assert.equal(needsFit(0.93, 0.93), false);
  assert.equal(needsFit(0.5, 0.3), false);
});

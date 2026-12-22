// Pure: the drawing's zoom and pan maths (no DOM, so node --test runs it).
// A view places the drawing on the screen: a screen point p shows the drawing
// point (p - (x, y)) / scale.

export interface View {
  scale: number;
  x: number;
  y: number;
}

export interface Point {
  x: number;
  y: number;
}

export interface Size {
  width: number;
  height: number;
}

/** Space the chrome takes at each edge of the viewport; fitting avoids it. */
export interface Insets {
  top: number;
  right: number;
  bottom: number;
  left: number;
}

export const MIN_SCALE = 0.1;
export const MAX_SCALE = 8;

export function clampScale(scale: number): number {
  return Math.min(MAX_SCALE, Math.max(MIN_SCALE, scale));
}

/** Zoom to `scale`, keeping the drawing point under the screen point `at` in place. */
export function zoomAt(view: View, scale: number, at: Point): View {
  const s = clampScale(scale);
  const k = s / view.scale;
  return { scale: s, x: at.x - (at.x - view.x) * k, y: at.y - (at.y - view.y) * k };
}

/**
 * The whole drawing, centred in the viewport less its insets. Fit shrinks a large
 * drawing but never enlarges a small one past 100 %.
 */
export function fitView(viewport: Size, drawing: Size, insets: Insets): View {
  const width = viewport.width - insets.left - insets.right;
  const height = viewport.height - insets.top - insets.bottom;
  const scale = clampScale(Math.min(width / drawing.width, height / drawing.height, 1));
  return {
    scale,
    x: insets.left + (width - drawing.width * scale) / 2,
    y: insets.top + (height - drawing.height * scale) / 2,
  };
}

const midpoint = ([a, b]: readonly [Point, Point]): Point => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
const distance = ([a, b]: readonly [Point, Point]): number => Math.hypot(b.x - a.x, b.y - a.y);

/**
 * Two fingers moved from `from` to `to`, starting at view `start`: the scale follows
 * the distance between them, and the drawing point under their first midpoint stays
 * under their midpoint now.
 */
export function pinchView(start: View, from: readonly [Point, Point], to: readonly [Point, Point]): View {
  const before = distance(from);
  const scale = clampScale(before > 0 ? (start.scale * distance(to)) / before : start.scale);
  const a = midpoint(from);
  const b = midpoint(to);
  const k = scale / start.scale;
  return { scale, x: b.x - (a.x - start.x) * k, y: b.y - (a.y - start.y) * k };
}

/** 0.2928 reads "29%". */
export function percent(scale: number): string {
  return `${Math.round(scale * 100)}%`;
}

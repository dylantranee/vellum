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
  return scale;
}

export function zoomAt(view: View, _scale: number, _at: Point): View {
  return view;
}

export function fitView(_viewport: Size, _drawing: Size, _insets: Insets): View {
  return { scale: 1, x: 0, y: 0 };
}

export function pinchView(start: View, _from: readonly [Point, Point], _to: readonly [Point, Point]): View {
  return start;
}

export function percent(scale: number): string {
  return String(scale);
}

// The drawing: shows the last good drawing, with zoom, pan, Fit and pinch. Only
// the server draws; this module places the SVG. The view (scale and offset) is a
// CSS transform on the canvas. A drawing that shows as a whole is fitted again when a
// compile makes it reach out of sight; once zoomed in or panned away, the view survives, so
// the area being looked at stays in place. The maths is in core/zoom.ts.
import { required } from "../shared/dom.ts";
import { fitView, needsFit, pinchView, shownPart, zoomAt, type Insets, type Point, type Size, type View } from "../core/zoom.ts";

const STEP = 1.25;

export interface PreviewOptions {
  /** The chrome over the viewport's edges. */
  insets: () => Insets;
}

export interface Preview {
  /** Fits the first one with anything drawn, and later ones unless only a part was in view. */
  show(markup: string, drawn: boolean): void;
  fitNext(): void;
  zoomIn(): void;
  zoomOut(): void;
  actualSize(): void;
  fit(): void;
  /** In screen pixels. */
  panBy(dx: number, dy: number): void;
  /** The last good drawing's markup, or null before the first one. */
  readonly svg: string | null;
}

export function createPreview(sheet: HTMLElement, { insets }: PreviewOptions): Preview {
  const viewport = required(sheet, ".sheet-viewport");
  const canvas = required(sheet, ".sheet-canvas");
  let svg: string | null = null;
  let view: View = { scale: 1, x: 0, y: 0 };
  let placed = false;
  // True while the view is the fitted one; resizing the sheet or a new drawing then fits again.
  let fitted = false;

  function apply(next: View): void {
    view = next;
    canvas.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
  }

  function drawingSize(): Size | null {
    const el = canvas.querySelector("svg");
    if (!el) return null;
    const frame = el.viewBox?.baseVal;
    const width = parseFloat(el.getAttribute("width") ?? "") || frame?.width || 0;
    const height = parseFloat(el.getAttribute("height") ?? "") || frame?.height || 0;
    return width && height ? { width, height } : null;
  }

  function zoomTo(scale: number, at: Point): void {
    fitted = false;
    apply(zoomAt(view, scale, at));
  }

  const centre = (): Point => ({ x: viewport.clientWidth / 2, y: viewport.clientHeight / 2 });

  function fit(): void {
    const size = drawingSize();
    if (!size) return;
    fitted = true;
    apply(fitView({ width: viewport.clientWidth, height: viewport.clientHeight }, size, insets()));
  }

  function shown(): number {
    const size = drawingSize();
    if (!size) return 0;
    return shownPart(view, { width: viewport.clientWidth, height: viewport.clientHeight }, size, insets());
  }

  const local = (event: PointerEvent | WheelEvent): Point => {
    const r = viewport.getBoundingClientRect();
    return { x: event.clientX - r.left, y: event.clientY - r.top };
  };

  viewport.addEventListener(
    "wheel",
    (event) => {
      event.preventDefault();
      const factor = Math.exp(-event.deltaY * (event.ctrlKey ? 0.01 : 0.0015));
      zoomTo(view.scale * factor, local(event));
    },
    { passive: false },
  );

  // One pointer pans; two pinch. Each gesture starts from a snapshot of the view.
  const pointers = new Map<number, Point>();
  let gesture: { view: View; points: Map<number, Point> } | null = null;

  function startGesture(): void {
    gesture = pointers.size ? { view, points: new Map(pointers) } : null;
    viewport.classList.toggle("is-panning", pointers.size > 0);
  }

  viewport.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "mouse" && event.button !== 0) return;
    if (pointers.size >= 2) return;
    viewport.setPointerCapture(event.pointerId);
    pointers.set(event.pointerId, local(event));
    startGesture();
  });
  viewport.addEventListener("pointermove", (event) => {
    if (!gesture || !pointers.has(event.pointerId)) return;
    pointers.set(event.pointerId, local(event));
    fitted = false;
    const ids = [...gesture.points.keys()];
    const [a, b] = ids;
    if (ids.length === 1 && a !== undefined) {
      const from = gesture.points.get(a);
      const to = pointers.get(a);
      if (from && to) apply({ ...gesture.view, x: gesture.view.x + to.x - from.x, y: gesture.view.y + to.y - from.y });
    } else if (a !== undefined && b !== undefined) {
      const from = [gesture.points.get(a), gesture.points.get(b)] as const;
      const to = [pointers.get(a), pointers.get(b)] as const;
      if (from[0] && from[1] && to[0] && to[1]) apply(pinchView(gesture.view, [from[0], from[1]], [to[0], to[1]]));
    }
  });
  const endPointer = (event: PointerEvent): void => {
    if (!pointers.delete(event.pointerId)) return;
    startGesture();
  };
  viewport.addEventListener("pointerup", endPointer);
  viewport.addEventListener("pointercancel", endPointer);

  new ResizeObserver(() => {
    if (fitted) fit();
  }).observe(viewport);

  return {
    show(markup, drawn) {
      const before = shown();
      canvas.innerHTML = markup;
      svg = markup;
      if (drawn && (!placed || fitted || needsFit(before, shown()))) {
        placed = true;
        fit();
      }
    },
    fitNext() {
      placed = false;
    },
    zoomIn: () => zoomTo(view.scale * STEP, centre()),
    zoomOut: () => zoomTo(view.scale / STEP, centre()),
    actualSize: () => zoomTo(1, centre()),
    fit,
    panBy(dx, dy) {
      fitted = false;
      apply({ ...view, x: view.x + dx, y: view.y + dy });
    },
    get svg() {
      return svg;
    },
  };
}

// The sheet: shows the last good drawing, with zoom and pan. Only the server draws;
// this module places the SVG. The view (scale and offset) is a CSS transform on the
// canvas and survives recompiles, so the area being looked at stays in place.

const MIN_SCALE = 0.1;
const MAX_SCALE = 8;
const STEP = 1.25;
const FIT_MARGIN = 24;

const clamp = (s) => Math.min(MAX_SCALE, Math.max(MIN_SCALE, s));

export function createPreview(sheet) {
  const viewport = sheet.querySelector(".sheet-viewport");
  const canvas = sheet.querySelector(".sheet-canvas");
  const empty = sheet.querySelector(".sheet-empty");
  const listeners = [];
  let svg = null;
  let view = { scale: 1, x: 0, y: 0 };
  let placed = false;
  // True while the view is the fitted one; resizing the sheet then fits again.
  let fitted = false;

  function apply(next) {
    view = next;
    canvas.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.scale})`;
    for (const fn of listeners) fn(view.scale);
  }

  function drawingSize() {
    const el = canvas.querySelector("svg");
    if (!el) return null;
    const frame = el.viewBox?.baseVal;
    const width = parseFloat(el.getAttribute("width")) || frame?.width || 0;
    const height = parseFloat(el.getAttribute("height")) || frame?.height || 0;
    return width && height ? { width, height } : null;
  }

  /** Zoom to `scale`, keeping the sheet point under (cx, cy) in place. */
  function zoomAt(scale, cx, cy) {
    const s = clamp(scale);
    const k = s / view.scale;
    fitted = false;
    apply({ scale: s, x: cx - (cx - view.x) * k, y: cy - (cy - view.y) * k });
  }

  const centre = () => [viewport.clientWidth / 2, viewport.clientHeight / 2];

  function fit() {
    const size = drawingSize();
    if (!size) return;
    const w = viewport.clientWidth - 2 * FIT_MARGIN;
    const h = viewport.clientHeight - 2 * FIT_MARGIN;
    // Fit shrinks a large drawing but never enlarges a small one past 100%.
    const s = clamp(Math.min(w / size.width, h / size.height, 1));
    fitted = true;
    apply({
      scale: s,
      x: (viewport.clientWidth - size.width * s) / 2,
      y: (viewport.clientHeight - size.height * s) / 2,
    });
  }

  viewport.addEventListener(
    "wheel",
    (event) => {
      event.preventDefault();
      const r = viewport.getBoundingClientRect();
      const factor = Math.exp(-event.deltaY * (event.ctrlKey ? 0.01 : 0.0015));
      zoomAt(view.scale * factor, event.clientX - r.left, event.clientY - r.top);
    },
    { passive: false },
  );

  let drag = null;
  viewport.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    drag = { id: event.pointerId, x: event.clientX - view.x, y: event.clientY - view.y };
    viewport.setPointerCapture(event.pointerId);
    viewport.classList.add("is-panning");
  });
  viewport.addEventListener("pointermove", (event) => {
    if (drag?.id !== event.pointerId) return;
    fitted = false;
    apply({ ...view, x: event.clientX - drag.x, y: event.clientY - drag.y });
  });
  const endDrag = (event) => {
    if (drag?.id !== event.pointerId) return;
    drag = null;
    viewport.classList.remove("is-panning");
  };
  viewport.addEventListener("pointerup", endDrag);
  viewport.addEventListener("pointercancel", endDrag);

  new ResizeObserver(() => {
    if (fitted) fit();
  }).observe(viewport);

  return {
    /** Put a freshly compiled drawing on the sheet; the first one is fitted. */
    show(markup, summary) {
      canvas.innerHTML = markup;
      svg = markup;
      // Every count in the summary is zero only when there is nothing to draw.
      const drawn = summary ? Object.values(summary).some((n) => n > 0) : true;
      empty.hidden = drawn;
      canvas.hidden = !drawn;
      if (!placed && drawn) {
        placed = true;
        fit();
      }
    },
    /** Fit the next drawing to the sheet, as after opening another file. */
    fitNext() {
      placed = false;
    },
    zoomIn: () => zoomAt(view.scale * STEP, ...centre()),
    zoomOut: () => zoomAt(view.scale / STEP, ...centre()),
    actualSize: () => zoomAt(1, ...centre()),
    fit,
    /** Call `fn(scale)` whenever the zoom or pan changes. */
    onView(fn) {
      listeners.push(fn);
      fn(view.scale);
    },
    /** The SVG markup of the last good drawing, or null before the first one. */
    get svg() {
      return svg;
    },
  };
}

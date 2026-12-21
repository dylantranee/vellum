// The editor card's right edge: drag it, or focus it and use the arrow keys, to
// change the editor's width. The width is remembered in localStorage and set as
// --editor-width on the page, which places the editor, the panel and the drawing.

const KEY = "vellum.editor-width";
const MIN = 320;
const DEFAULT = 470;
const KEY_STEP = 16;
/** The drawing keeps at least this much of the window. */
const DRAWING_MIN = 360;

export interface SplitOptions {
  onResize?: () => void;
}

export function createSplit(page: HTMLElement, divider: HTMLElement, { onResize = () => {} }: SplitOptions = {}): void {
  const max = (): number => Math.max(MIN, window.innerWidth - DRAWING_MIN);
  // The width asked for; a narrow window shows less of it without forgetting it.
  let wanted = DEFAULT;
  let width = DEFAULT;

  function set(px: number, save = true): void {
    wanted = Math.round(Math.max(MIN, Math.min(px, save ? max() : Infinity)));
    width = Math.min(max(), wanted);
    page.style.setProperty("--editor-width", `${width}px`);
    divider.setAttribute("aria-valuenow", String(width));
    divider.setAttribute("aria-valuemax", String(max()));
    if (save) localStorage.setItem(KEY, String(wanted));
    onResize();
  }

  const saved = parseFloat(localStorage.getItem(KEY) ?? "");
  set(Number.isFinite(saved) ? saved : DEFAULT, false);
  window.addEventListener("resize", () => set(wanted, false));

  // The editor card starts 16 px from the window's left edge. The divider is wider
  // than the edge it moves, so a drag keeps the pointer where it grabbed.
  let grab = 0;
  const widthAt = (clientX: number): number => clientX - 16 - grab;

  divider.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    grab = event.clientX - 16 - width;
    divider.setPointerCapture(event.pointerId);
    page.classList.add("is-resizing");
  });
  divider.addEventListener("pointermove", (event) => {
    if (divider.hasPointerCapture(event.pointerId)) set(widthAt(event.clientX));
  });
  const stop = (event: PointerEvent): void => {
    if (divider.hasPointerCapture(event.pointerId)) divider.releasePointerCapture(event.pointerId);
    page.classList.remove("is-resizing");
  };
  divider.addEventListener("pointerup", stop);
  divider.addEventListener("pointercancel", stop);

  const steps: Partial<Record<string, number>> = { ArrowLeft: -KEY_STEP, ArrowRight: KEY_STEP };
  divider.addEventListener("keydown", (event) => {
    const step = steps[event.key];
    if (step) {
      event.preventDefault();
      set(width + step);
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      set(event.key === "Home" ? MIN : max());
    }
  });
}

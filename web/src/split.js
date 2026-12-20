// The divider between the editor and the sheet. Drag it, or focus it and use the
// arrow keys; the editor's share of the width is remembered in localStorage.

const KEY = "vellum.split";
const MIN = 20;
const MAX = 80;
const KEY_STEP = 2;

const clamp = (pct) => Math.min(MAX, Math.max(MIN, pct));

export function createSplit(workspace, divider, { onResize = () => {} } = {}) {
  function set(pct, save = true) {
    const value = clamp(pct);
    workspace.style.setProperty("--split", `${value}%`);
    divider.setAttribute("aria-valuenow", String(Math.round(value)));
    if (save) localStorage.setItem(KEY, String(value));
    onResize();
  }

  const saved = parseFloat(localStorage.getItem(KEY));
  set(Number.isFinite(saved) ? saved : 40, false);

  const percentAt = (clientX) => {
    const r = workspace.getBoundingClientRect();
    return ((clientX - r.left) / r.width) * 100;
  };

  divider.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    divider.setPointerCapture(event.pointerId);
    workspace.classList.add("is-resizing");
  });
  divider.addEventListener("pointermove", (event) => {
    if (divider.hasPointerCapture(event.pointerId)) set(percentAt(event.clientX));
  });
  const stop = (event) => {
    if (divider.hasPointerCapture(event.pointerId)) divider.releasePointerCapture(event.pointerId);
    workspace.classList.remove("is-resizing");
  };
  divider.addEventListener("pointerup", stop);
  divider.addEventListener("pointercancel", stop);

  divider.addEventListener("keydown", (event) => {
    const now = parseFloat(divider.getAttribute("aria-valuenow"));
    const step = { ArrowLeft: -KEY_STEP, ArrowRight: KEY_STEP }[event.key];
    if (step) {
      event.preventDefault();
      set(now + step);
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      set(event.key === "Home" ? MIN : MAX);
    }
  });
}

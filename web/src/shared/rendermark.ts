// The slow-render mark (docs/design.md, L5 with L7): a small pill with a turning
// ring at the drawing's top right. With a label it is a status region that says
// the label while it shows; without one it is only seen.
export function createRenderMark(host: HTMLElement, label?: string): (on: boolean) => void {
  const mark = document.createElement("div");
  mark.className = "render-mark";
  mark.innerHTML =
    '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false">' +
    '<circle cx="8" cy="8" r="6" fill="none" stroke="var(--rule)" stroke-width="2"/>' +
    '<path class="render-mark-arc" d="M8 2 A6 6 0 0 1 14 8" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round"/>' +
    "</svg>";
  const text = document.createElement("span");
  text.className = "sr-only";
  if (label) {
    mark.setAttribute("role", "status");
    mark.prepend(text);
  } else {
    mark.setAttribute("aria-hidden", "true");
  }
  host.append(mark);
  return (on) => {
    mark.classList.toggle("is-on", on);
    text.textContent = on && label ? label : "";
  };
}

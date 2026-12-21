// Phones (narrow, or short when held sideways) show the code or the drawing, never
// both: the Code / Drawing toggle sets data-layout on <body>. The same media query
// as style.css's phone block decides when that applies.
export const PHONE_QUERY = "(max-width: 599px), (max-height: 499px)";

export type Layout = "code" | "drawing";

export interface LayoutSwitch {
  readonly phone: MediaQueryList;
  readonly current: Layout;
  set(layout: Layout): void;
}

export function createLayout(body: HTMLElement, toggle: HTMLElement, onChange: (layout: Layout) => void): LayoutSwitch {
  const phone = window.matchMedia(PHONE_QUERY);
  const buttons = [...toggle.querySelectorAll<HTMLButtonElement>("button[data-layout]")];
  let current: Layout = body.dataset.layout === "drawing" ? "drawing" : "code";

  function set(layout: Layout): void {
    current = layout;
    body.dataset.layout = layout;
    for (const b of buttons) b.setAttribute("aria-pressed", String(b.dataset.layout === layout));
    onChange(layout);
  }

  for (const b of buttons) b.addEventListener("click", () => set(b.dataset.layout === "drawing" ? "drawing" : "code"));
  return {
    phone,
    get current() {
      return current;
    },
    set,
  };
}

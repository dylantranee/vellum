// Presenting (desktop): only the drawing, its tabs and Exit. body[data-presenting]
// hides the rest in style.css; Esc also exits, unless an open menu took it first.

export interface Present {
  readonly on: boolean;
  exit(): void;
}

export interface PresentOptions {
  /** Whether there is a drawing to present. */
  ready: () => boolean;
  onChange: () => void;
}

export function createPresent(
  page: HTMLElement,
  start: HTMLElement,
  exitPill: HTMLElement,
  viewport: HTMLElement,
  { ready, onChange }: PresentOptions,
): Present {
  function set(on: boolean): void {
    page.toggleAttribute("data-presenting", on);
    exitPill.hidden = !on;
    (on ? viewport : start).focus();
    onChange();
  }

  const present: Present = {
    get on() {
      return !exitPill.hidden;
    },
    exit() {
      if (present.on) set(false);
    },
  };
  start.addEventListener("click", () => {
    if (ready()) set(true);
  });
  exitPill.addEventListener("click", present.exit);
  window.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !event.defaultPrevented) present.exit();
  });
  return present;
}

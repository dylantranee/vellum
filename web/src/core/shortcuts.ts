// Pure: the playground's keyboard shortcuts (docs/design.md, "Keyboard shortcuts").
// Keys are matched on event.code, the physical key, because the character changes
// with the modifiers: Shift+0 gives ")", Shift+1 "!" and Mac Shift+Alt+C "Ç".
// Mac uses Cmd where the table says Ctrl. Single keys work only while the drawing
// has focus (WCAG 2.1.4). Esc is left to the panels and menus that own it.

export type Focus = "drawing" | "elsewhere";
export type Platform = "mac" | "other";

export interface KeyPress {
  code: string;
  key: string;
  ctrl: boolean;
  meta: boolean;
  shift: boolean;
  alt: boolean;
  focus: Focus;
  platform: Platform;
}

export type Shortcut =
  | { action: "open" | "save" | "download" | "copy-png" | "zoom-in" | "zoom-out" | "zoom-actual" | "fit" | "syntax" }
  | { action: "pan"; x: -1 | 0 | 1; y: -1 | 0 | 1; far: boolean };

const ARROWS: Readonly<Record<string, readonly [-1 | 0 | 1, -1 | 0 | 1]>> = {
  ArrowLeft: [-1, 0],
  ArrowRight: [1, 0],
  ArrowUp: [0, -1],
  ArrowDown: [0, 1],
};

/** The platform for navigator.platform (or userAgentData.platform). */
export function platformOf(name: string): Platform {
  return /^(mac|iphone|ipad|ipod)/i.test(name) ? "mac" : "other";
}

/** The shortcut a key press means here, or null when it is none. */
export function shortcutFor({ code, key, ctrl, meta, shift, alt, focus, platform }: KeyPress): Shortcut | null {
  const mod = platform === "mac" ? meta && !ctrl : ctrl && !meta;
  const plain = !ctrl && !meta;
  const drawing = focus === "drawing";

  if (mod && !alt) {
    if (shift) {
      if (code === "KeyE") return { action: "download" };
      if (code === "Slash") return { action: "syntax" };
      return null;
    }
    if (code === "KeyO") return { action: "open" };
    if (code === "KeyS") return { action: "save" };
    if (drawing && code === "Equal") return { action: "zoom-in" };
    if (drawing && code === "Minus") return { action: "zoom-out" };
    return null;
  }
  if (plain && alt && shift && code === "KeyC") return { action: "copy-png" };
  if (!plain || alt || !drawing) return null;

  if (key === "?") return { action: "syntax" };
  if (shift && code === "Digit0") return { action: "zoom-actual" };
  if (shift && code === "Digit1") return { action: "fit" };
  if (!shift && code === "Equal") return { action: "zoom-in" };
  if (!shift && code === "Minus") return { action: "zoom-out" };
  const arrow = ARROWS[code];
  return arrow ? { action: "pan", x: arrow[0], y: arrow[1], far: shift } : null;
}

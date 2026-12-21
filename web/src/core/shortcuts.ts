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
  | { action: "open" | "save" | "export" | "copy-png" | "zoom-in" | "zoom-out" | "zoom-actual" | "fit" | "syntax" }
  | { action: "pan"; x: -1 | 0 | 1; y: -1 | 0 | 1; far: boolean };

/** The platform for navigator.platform (or userAgentData.platform). */
export function platformOf(_name: string): Platform {
  return "other";
}

/** The shortcut a key press means here, or null when it is none. */
export function shortcutFor(_press: KeyPress): Shortcut | null {
  return null;
}

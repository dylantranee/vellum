// Pure: which menu items keep their menu open when chosen (docs/design.md,
// "Playground"). The copies show "Copied" on the item itself, so their menu stays
// open for it; every other item closes its menu, as the menu pattern does.

const KEEP_OPEN = new Set(["copy-png", "copy-svg", "share"]);

/** Whether choosing the item named `action` (its id or data-action) leaves its menu open. */
export function keepsMenuOpen(action: string): boolean {
  return KEEP_OPEN.has(action);
}

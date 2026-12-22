// Pure: which menu items keep their menu open when chosen. The copies show "Copied" on the item itself, so their menu stays
// open for it; every other item closes its menu, as the menu pattern does.

const KEEP_OPEN = new Set(["copy-png", "copy-svg", "share"]);

/** `action` is the item's id or data-action. */
export function keepsMenuOpen(action: string): boolean {
  return KEEP_OPEN.has(action);
}

// A menu button (WAI-ARIA menu pattern): the button opens its menu and focuses the
// first item; arrow keys, Home and End move between items; Esc closes the menu and
// returns focus to the button; Tab, a click outside or choosing an item closes it,
// unless `keepOpen` says the item stays (the copies, which show "Copied" in place).

export interface Menu {
  readonly isOpen: boolean;
  open(): void;
  close(): void;
}

export function createMenu(
  button: HTMLElement,
  menu: HTMLElement,
  keepOpen: (item: HTMLElement) => boolean = () => false,
): Menu {
  const items = (): HTMLElement[] =>
    [...menu.querySelectorAll<HTMLElement>('[role="menuitem"]')].filter((el) => !el.hidden);

  function setOpen(open: boolean): void {
    menu.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
  }

  function focusItem(index: number): void {
    const list = items();
    if (list.length) list[(index + list.length) % list.length]?.focus();
  }

  const menuApi: Menu = {
    get isOpen() {
      return !menu.hidden;
    },
    open() {
      setOpen(true);
      focusItem(0);
    },
    close() {
      setOpen(false);
    },
  };

  setOpen(false);
  button.addEventListener("click", () => {
    if (button.getAttribute("aria-disabled") === "true") return;
    if (menuApi.isOpen) menuApi.close();
    else menuApi.open();
  });
  button.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowDown" && event.key !== "ArrowUp") return;
    if (button.getAttribute("aria-disabled") === "true") return;
    event.preventDefault();
    setOpen(true);
    focusItem(event.key === "ArrowDown" ? 0 : -1);
  });
  menu.addEventListener("keydown", (event) => {
    const list = items();
    const at = list.indexOf(document.activeElement as HTMLElement);
    const moves: Partial<Record<string, number>> = {
      ArrowDown: at + 1,
      ArrowUp: at - 1,
      Home: 0,
      End: -1,
    };
    const next = moves[event.key];
    if (next !== undefined) {
      event.preventDefault();
      focusItem(next);
    } else if (event.key === "Escape") {
      event.preventDefault();
      event.stopPropagation();
      menuApi.close();
      button.focus();
    } else if (event.key === "Tab") {
      menuApi.close();
    }
  });
  // Choosing an item closes the menu; the item's own click handler does the work.
  menu.addEventListener("click", (event) => {
    const item = (event.target as Element).closest<HTMLElement>('[role="menuitem"]');
    if (item && !keepOpen(item)) menuApi.close();
  });
  document.addEventListener("pointerdown", (event) => {
    const target = event.target as Node;
    if (menuApi.isOpen && !menu.contains(target) && !button.contains(target)) menuApi.close();
  });
  return menuApi;
}

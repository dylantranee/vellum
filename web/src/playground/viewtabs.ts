// The tabs over the drawing (core/views.ts decides which there are). The button of a
// tab that several drawings share opens a menu of them, so the arrow keys only focus
// it, while they open any other tab at once.
import { createMenu } from "./menu.ts";
import { moveWithKeys, selectTab } from "../shared/tablist.ts";
import { required } from "../shared/dom.ts";
import { menuLabel, tabLabel, type ViewTab } from "../core/views.ts";

const MENU_GAP = 6;
const MENU_OUTDENT = 9;
const MENU_EDGE = 12;

export interface ViewTabs {
  /** No tabs hides the pill. */
  show(tabs: readonly ViewTab[], open: string): void;
  readonly selected: HTMLElement | null;
}

interface SharedTab {
  button: HTMLElement;
  label: HTMLElement;
  menu: HTMLElement;
}

/** `panel` is the drawing the tabs switch. */
export function createViewTabs(root: HTMLElement, panel: HTMLElement, onChoose: (key: string) => void): ViewTabs {
  const tablist = required(root, '[role="tablist"]');
  const menuTemplate = required(root, '[role="menu"]');
  const buttonTemplate = required(root, "[data-shared]");
  const sharedTabs = new Map<string, SharedTab>();
  let selected: HTMLElement | null = null;
  let shown = "";

  menuTemplate.remove();
  buttonTemplate.remove();

  /** Kept once made, since a menu listens on the document. */
  function sharedTab(id: string): SharedTab {
    const known = sharedTabs.get(id);
    if (known) return known;
    const button = buttonTemplate.cloneNode(true) as HTMLElement;
    const menu = menuTemplate.cloneNode(false) as HTMLElement;
    button.id = `tab-${id}`;
    menu.setAttribute("aria-labelledby", button.id);
    root.append(menu);
    createMenu(button, menu);
    menu.addEventListener("click", (event) => {
      const key = (event.target as Element).closest<HTMLElement>("[data-key]")?.dataset.key;
      if (!key) return;
      onChoose(key);
      button.focus();
    });
    const made = { button, label: required(button, ".tab-label"), menu };
    new MutationObserver(() => placeMenu(made)).observe(menu, { attributeFilter: ["hidden"] });
    sharedTabs.set(id, made);
    return made;
  }

  function showEdges(): void {
    const more = tablist.scrollWidth - tablist.clientWidth;
    tablist.toggleAttribute("data-more-start", tablist.scrollLeft > 1);
    tablist.toggleAttribute("data-more-end", more - tablist.scrollLeft > 1);
  }

  function reveal(): void {
    selected?.scrollIntoView({ block: "nearest", inline: "nearest" });
    showEdges();
  }

  function placeMenu({ button, menu }: SharedTab): void {
    if (menu.hidden) return;
    const { left } = button.getBoundingClientRect();
    const top = tablist.getBoundingClientRect().bottom + MENU_GAP;
    const right = document.documentElement.clientWidth - MENU_EDGE;
    menu.style.left = `${Math.max(MENU_EDGE, Math.min(left - MENU_OUTDENT, right - menu.offsetWidth))}px`;
    menu.style.top = `${top}px`;
    menu.style.maxHeight = `${document.documentElement.clientHeight - top - MENU_EDGE}px`;
  }

  const placeMenus = (): void => sharedTabs.forEach(placeMenu);

  function plainTab({ label, views: [view] }: ViewTab): HTMLElement {
    const tab = document.createElement("button");
    tab.type = "button";
    tab.id = `tab-${view.key}`;
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panel.id);
    tab.dataset.key = view.key;
    tab.textContent = label;
    return tab;
  }

  function menuItem(tab: ViewTab, view: ViewTab["views"][number]): HTMLElement {
    const item = document.createElement("button");
    item.type = "button";
    item.setAttribute("role", "menuitemradio");
    item.dataset.key = view.key;
    item.textContent = menuLabel(tab, view);
    return item;
  }

  /** Rebuilt only when the tabs changed, so a compile takes no focus and moves nothing. */
  function build(tabs: readonly ViewTab[]): void {
    const now = JSON.stringify(tabs.map(({ label, views }) => [label, views.map((v) => [v.key, v.label])]));
    if (now === shown) return;
    shown = now;
    const focused = root.contains(document.activeElement);
    for (const { button, menu } of sharedTabs.values()) {
      menu.hidden = true;
      menu.replaceChildren();
      button.setAttribute("aria-expanded", "false");
    }
    tablist.replaceChildren(
      ...tabs.map((tab) => {
        if (tab.views.length === 1) return plainTab(tab);
        const { button, menu } = sharedTab(tab.id);
        menu.replaceChildren(...tab.views.map((view) => menuItem(tab, view)));
        return button;
      }),
    );
    if (focused) queueMicrotask(() => (selected ?? panel).focus());
  }

  moveWithKeys(tablist, (tab) => {
    if (tab.dataset.key) onChoose(tab.dataset.key);
  });
  tablist.addEventListener("click", (event) => {
    const key = (event.target as Element).closest<HTMLElement>('[role="tab"]')?.dataset.key;
    if (key) onChoose(key);
  });
  tablist.addEventListener("scroll", () => (showEdges(), placeMenus()), { passive: true });
  // Also runs when the pill comes on screen, as on a phone's Drawing view.
  new ResizeObserver(() => (reveal(), placeMenus())).observe(tablist);

  return {
    show(tabs, open) {
      build(tabs);
      root.hidden = tabs.length === 0;
      const at = tabs.findIndex((tab) => tab.views.some((view) => view.key === open));
      selected = (tablist.children[at] as HTMLElement | undefined) ?? null;
      if (!selected) return;
      for (const tab of tabs) {
        if (tab.views.length === 1) continue;
        const { label, menu } = sharedTab(tab.id);
        label.textContent = tabLabel(tab, open);
        for (const item of menu.querySelectorAll<HTMLElement>("[data-key]")) {
          item.setAttribute("aria-checked", String(item.dataset.key === open));
        }
      }
      selectTab(tablist, selected);
      reveal();
    },
    get selected() {
      return selected;
    },
  };
}

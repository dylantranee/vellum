// The tabs over the drawing (core/views.ts decides which there are). Component
// drawings share the last tab: its button opens a menu of them, so the arrow keys
// only focus it, while they open any other tab at once.
import { createMenu } from "./menu.ts";
import { moveWithKeys, selectTab } from "../shared/tablist.ts";
import { required } from "../shared/dom.ts";
import { tabLabel, type ViewTab } from "../core/views.ts";

const MENU_GAP = 6;
const MENU_OUTDENT = 9;
const MENU_EDGE = 12;

export interface ViewTabs {
  /** Show `tabs` with the drawing `open` selected; no tabs hides the pill. */
  show(tabs: readonly ViewTab[], open: string): void;
  /** The tab of the open drawing. */
  readonly selected: HTMLElement | null;
}

/** `panel` is the drawing the tabs switch. */
export function createViewTabs(root: HTMLElement, panel: HTMLElement, onChoose: (key: string) => void): ViewTabs {
  const tablist = required(root, '[role="tablist"]');
  const menu = required(root, '[role="menu"]');
  const shared = required(root, "[data-shared]");
  const sharedLabel = required(shared, ".tab-label");
  let selected: HTMLElement | null = null;
  let shown = "";

  createMenu(shared, menu);
  shared.remove();

  function showEdges(): void {
    const more = tablist.scrollWidth - tablist.clientWidth;
    tablist.toggleAttribute("data-more-start", tablist.scrollLeft > 1);
    tablist.toggleAttribute("data-more-end", more - tablist.scrollLeft > 1);
  }

  function reveal(): void {
    selected?.scrollIntoView({ block: "nearest", inline: "nearest" });
    showEdges();
  }

  /** Under its tab, and inside the window. */
  function placeMenu(): void {
    if (menu.hidden) return;
    const { left } = shared.getBoundingClientRect();
    const top = tablist.getBoundingClientRect().bottom + MENU_GAP;
    const right = document.documentElement.clientWidth - MENU_EDGE;
    menu.style.left = `${Math.max(MENU_EDGE, Math.min(left - MENU_OUTDENT, right - menu.offsetWidth))}px`;
    menu.style.top = `${top}px`;
    menu.style.maxHeight = `${document.documentElement.clientHeight - top - MENU_EDGE}px`;
  }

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

  function menuItem({ key, label }: ViewTab["views"][number]): HTMLElement {
    const item = document.createElement("button");
    item.type = "button";
    item.setAttribute("role", "menuitemradio");
    item.dataset.key = key;
    item.textContent = label;
    return item;
  }

  /** Rebuilt only when the tabs changed, so a compile takes no focus and moves nothing. */
  function build(tabs: readonly ViewTab[]): void {
    const now = JSON.stringify(tabs.map(({ label, views }) => [label, views.map((v) => [v.key, v.label])]));
    if (now === shown) return;
    shown = now;
    const focused = tablist.contains(document.activeElement) || menu.contains(document.activeElement);
    menu.hidden = true;
    shared.setAttribute("aria-expanded", "false");
    const group = tabs.find((tab) => tab.views.length > 1);
    menu.replaceChildren(...(group?.views ?? []).map(menuItem));
    tablist.replaceChildren(...tabs.map((tab) => (tab === group ? shared : plainTab(tab))));
    if (focused) queueMicrotask(() => (selected ?? panel).focus());
  }

  moveWithKeys(tablist, (tab) => {
    if (tab.dataset.key) onChoose(tab.dataset.key);
  });
  tablist.addEventListener("click", (event) => {
    const key = (event.target as Element).closest<HTMLElement>('[role="tab"]')?.dataset.key;
    if (key) onChoose(key);
  });
  menu.addEventListener("click", (event) => {
    const key = (event.target as Element).closest<HTMLElement>("[data-key]")?.dataset.key;
    if (!key) return;
    onChoose(key);
    shared.focus();
  });
  tablist.addEventListener("scroll", () => (showEdges(), placeMenu()), { passive: true });
  new MutationObserver(placeMenu).observe(menu, { attributeFilter: ["hidden"] });
  // Also runs when the pill comes on screen, as on a phone's Drawing view.
  new ResizeObserver(() => (reveal(), placeMenu())).observe(tablist);

  return {
    show(tabs, open) {
      build(tabs);
      root.hidden = tabs.length === 0;
      const at = tabs.findIndex((tab) => tab.views.some((view) => view.key === open));
      selected = (tablist.children[at] as HTMLElement | undefined) ?? null;
      if (!selected) return;
      const group = tabs.find((tab) => tab.views.length > 1);
      if (group) sharedLabel.textContent = tabLabel(group, open);
      for (const item of menu.querySelectorAll<HTMLElement>("[data-key]")) {
        item.setAttribute("aria-checked", String(item.dataset.key === open));
      }
      selectTab(tablist, selected);
      reveal();
    },
    get selected() {
      return selected;
    },
  };
}

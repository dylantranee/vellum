// The keyboard and selection of a tablist (WAI-ARIA tabs pattern): one tab is in the
// tab order, and the arrow keys, Home and End move between them.

const tabsOf = (tablist: HTMLElement): HTMLElement[] => [...tablist.querySelectorAll<HTMLElement>('[role="tab"]')];

export function selectTab(tablist: HTMLElement, selected: HTMLElement): void {
  for (const tab of tabsOf(tablist)) {
    tab.setAttribute("aria-selected", String(tab === selected));
    tab.tabIndex = tab === selected ? 0 : -1;
  }
}

/** `onMove` gets the tab a key moved the focus to. */
export function moveWithKeys(tablist: HTMLElement, onMove: (tab: HTMLElement) => void): void {
  tablist.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const tabs = tabsOf(tablist);
    const at = tabs.indexOf(document.activeElement as HTMLElement);
    const moves: Partial<Record<string, number>> = { ArrowRight: at + 1, ArrowLeft: at - 1, Home: 0, End: -1 };
    const next = moves[event.key];
    if (at < 0 || next === undefined) return;
    event.preventDefault();
    const tab = tabs[(next + tabs.length) % tabs.length];
    tab.focus();
    onMove(tab);
  });
}

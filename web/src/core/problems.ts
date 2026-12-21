// Pure: the header row above the problem list (docs/design.md, "Playground",
// Error). It counts the errors; once the list stops fitting it becomes a toggle
// that collapses the list. No DOM, so node --test runs it directly.

/** How the header shows: not at all, as a plain row, or as a toggle, open or shut. */
export type ProblemsHead = "none" | "plain" | "expanded" | "collapsed";

/** "1 problem", "100 problems". */
export function problemsLabel(count: number): string {
  return count === 1 ? "1 problem" : `${count} problems`;
}

/** Which header to show for `count` errors, whether the open list overflows, and the user's choice. */
export function problemsHead(state: { count: number; overflows: boolean; collapsed: boolean }): ProblemsHead {
  if (state.count === 0) return "none";
  // Collapsing a list that fits gains the editor nothing.
  if (!state.overflows) return "plain";
  return state.collapsed ? "collapsed" : "expanded";
}

/** The user's collapse lasts until the errors are gone; the next errors open the list. */
export function stillCollapsed(collapsed: boolean, count: number): boolean {
  return collapsed && count > 0;
}

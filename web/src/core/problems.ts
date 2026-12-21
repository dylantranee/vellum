// Pure: the header row above the problem list (docs/design.md, "Playground",
// Error). It counts the errors; once the list stops fitting it becomes a toggle
// that collapses the list. No DOM, so node --test runs it directly.

/** How the header shows: not at all, as a plain row, or as a toggle, open or shut. */
export type ProblemsHead = "none" | "plain" | "expanded" | "collapsed";

/** "1 problem", "100 problems". */
export function problemsLabel(_count: number): string {
  return "";
}

/** Which header to show for `count` errors, whether the open list overflows, and the user's choice. */
export function problemsHead(_state: { count: number; overflows: boolean; collapsed: boolean }): ProblemsHead {
  return "none";
}

/** The user's collapse lasts until the errors are gone; the next errors open the list. */
export function stillCollapsed(collapsed: boolean, _count: number): boolean {
  return collapsed;
}

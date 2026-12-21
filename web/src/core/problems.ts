export type ProblemsHead = "none" | "plain" | "expanded" | "collapsed";

export function problemsLabel(count: number): string {
  return count === 1 ? "1 problem" : `${count} problems`;
}

export function problemsHead(state: { count: number; overflows: boolean; collapsed: boolean }): ProblemsHead {
  if (state.count === 0) return "none";
  if (!state.overflows) return "plain";
  return state.collapsed ? "collapsed" : "expanded";
}

export function stillCollapsed(collapsed: boolean, count: number): boolean {
  return collapsed && count > 0;
}

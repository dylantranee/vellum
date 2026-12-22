export type ProblemsHead = "none" | "plain" | "expanded" | "collapsed";

export function problemsLabel(count: number): string {
  return count === 1 ? "1 problem" : `${count} problems`;
}

export function problemsHead(state: { count: number; collapsed: boolean }): ProblemsHead {
  if (state.count === 0) return "none";
  if (state.count === 1) return "plain";
  return state.collapsed ? "collapsed" : "expanded";
}

export function stillCollapsed(collapsed: boolean, count: number): boolean {
  return collapsed && count > 0;
}

/** Line 0 marks a problem with no place in the source, such as a source over the size limit. */
export function problemPosition(line: number, col: number): string {
  return line > 0 ? `${line}:${col}` : "";
}

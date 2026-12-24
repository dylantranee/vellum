export type ProblemsHead = "none" | "plain" | "expanded" | "collapsed";

export function problemsLabel(count: number): string {
  return count === 1 ? "1 problem" : `${count} problems`;
}

export function problemsHead(state: { count: number; collapsed: boolean }): ProblemsHead {
  if (state.count === 0) return "none";
  if (state.count === 1) return "plain";
  return state.collapsed ? "collapsed" : "expanded";
}

/** A source with errors has no warnings listed. */
export interface Counts {
  errors: number;
  warnings: number;
}

export function countLabel({ errors, warnings }: Counts): string {
  if (errors) return problemsLabel(errors);
  if (warnings) return warnings === 1 ? "1 warning" : `${warnings} warnings`;
  return "";
}

export interface Collapsed {
  errors: boolean;
  warnings: boolean;
}

/** Errors hide whether the warnings are gone, so a mistake while typing does not open them. */
export function stillCollapsed(collapsed: Collapsed, { errors, warnings }: Counts): Collapsed {
  return {
    errors: collapsed.errors && errors > 0,
    warnings: collapsed.warnings && (warnings > 0 || errors > 0),
  };
}

/** Line 0 marks a problem or warning with no place in the source. */
export function problemPosition(line: number, col: number): string {
  return line > 0 ? `${line}:${col}` : "";
}

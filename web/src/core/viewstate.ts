// Pure: the playground's view state after each compile (docs/design.md,
// "Playground", States). No DOM, so node --test runs it directly.
import { countLabel } from "./problems.ts";

export type ViewName = "drawing" | "error" | "offline" | "empty";

/** "switched" is another drawing opened; the others are how a compile ended. */
export type Outcome =
  | { kind: "drawing"; drawn: boolean; warnings?: number }
  | { kind: "switched"; drawn: boolean }
  | { kind: "error"; count: number }
  | { kind: "offline" };

export interface ViewState {
  /** body[data-view] */
  view: ViewName;
  /** A drawing with something in it is on the sheet (the last good one). */
  hasDrawing: boolean;
  exportEnabled: boolean;
  /** The red dot on Code (phones). */
  codeDot: "error" | "offline" | null;
  drawingDimmed: boolean;
  errorCount: number;
  warningCount: number;
  /** The new count in words when it changed; otherwise null. */
  announce: string | null;
}

export const INITIAL_VIEW: ViewState = {
  view: "drawing",
  hasDrawing: false,
  exportEnabled: false,
  codeDot: null,
  drawingDimmed: false,
  errorCount: 0,
  warningCount: 0,
  announce: null,
};

export function isDrawn(summary: Readonly<Record<string, number>>): boolean {
  return ["people", "systems", "containers", "components"].some((key) => (summary[key] ?? 0) > 0);
}

export function nextView(state: ViewState, outcome: Outcome): ViewState {
  if (outcome.kind === "switched") {
    const { drawn } = outcome;
    const stale = state.codeDot !== null;
    return {
      ...state,
      view: stale ? state.view : drawn ? "drawing" : "empty",
      hasDrawing: drawn,
      exportEnabled: drawn,
      drawingDimmed: stale && drawn,
      announce: null,
    };
  }
  const errorCount = outcome.kind === "error" ? outcome.count : outcome.kind === "drawing" ? 0 : state.errorCount;
  const warningCount =
    outcome.kind === "drawing" ? (outcome.warnings ?? 0) : outcome.kind === "error" ? 0 : state.warningCount;
  const label = countLabel({ errors: errorCount, warnings: warningCount });
  const before = countLabel({ errors: state.errorCount, warnings: state.warningCount });
  const announce = label !== before ? label : null;
  if (outcome.kind === "drawing") {
    const view = outcome.drawn ? "drawing" : "empty";
    return {
      view,
      hasDrawing: outcome.drawn,
      exportEnabled: outcome.drawn,
      codeDot: null,
      drawingDimmed: false,
      errorCount,
      warningCount,
      announce,
    };
  }
  // An error or an unreachable server keeps the last good drawing, dimmed.
  return {
    view: outcome.kind,
    hasDrawing: state.hasDrawing,
    exportEnabled: state.hasDrawing,
    codeDot: outcome.kind,
    drawingDimmed: state.hasDrawing,
    errorCount,
    warningCount,
    announce,
  };
}

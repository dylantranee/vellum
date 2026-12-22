// Pure: the playground's view state after each compile (docs/design.md,
// "Playground", States). No DOM, so node --test runs it directly.

export type ViewName = "drawing" | "error" | "offline" | "empty";

/** What one compile ended in, reduced to what the view needs, or another drawing opened. */
export type Outcome =
  | { kind: "drawing"; drawn: boolean }
  | { kind: "switched"; drawn: boolean }
  | { kind: "error"; count: number }
  | { kind: "offline" };

export interface ViewState {
  /** body[data-view] */
  view: ViewName;
  /** A drawing with something in it is on the sheet (the last good one). */
  hasDrawing: boolean;
  exportEnabled: boolean;
  /** The red dot on Code (phones), and why it is there. */
  codeDot: "error" | "offline" | null;
  /** The last good drawing is shown dimmed. */
  drawingDimmed: boolean;
  errorCount: number;
  /** The new error count when it changed, for the live region; otherwise null. */
  announce: number | null;
}

export const INITIAL_VIEW: ViewState = {
  view: "drawing",
  hasDrawing: false,
  exportEnabled: false,
  codeDot: null,
  drawingDimmed: false,
  errorCount: 0,
  announce: null,
};

/** Not the empty state: the drawing has a person, system, container or component. */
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
  const announce = errorCount !== state.errorCount ? errorCount : null;
  if (outcome.kind === "drawing") {
    const view = outcome.drawn ? "drawing" : "empty";
    return {
      view,
      hasDrawing: outcome.drawn,
      exportEnabled: outcome.drawn,
      codeDot: null,
      drawingDimmed: false,
      errorCount,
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
    announce,
  };
}

// Pure: the playground's view state after each compile (docs/design.md,
// "Playground", States). No DOM, so node --test runs it directly.

export type ViewName = "drawing" | "error" | "offline" | "empty";

/** What one compile ended in, reduced to what the view needs. */
export type Outcome =
  | { kind: "drawing"; drawn: boolean }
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

export function isDrawn(_summary: Readonly<Record<string, number>> | null): boolean {
  return true;
}

export function nextView(state: ViewState, _outcome: Outcome): ViewState {
  return state;
}

// The compile loop: 300 ms after the last edit the source goes to POST /compile.
// A sequence number drops answers that a newer request has overtaken. Errors and
// warnings become lint diagnostics in the editor and entries in the problem list; notes are
// diagnostics only. The last good drawing stays on the sheet, dimmed, until the
// source compiles again. An error on the line being typed waits (core/typinghold.ts).
import { StateEffect, type EditorState } from "@codemirror/state";
import { EditorView } from "@codemirror/view";
import { setDiagnostics, type Diagnostic } from "@codemirror/lint";
import {
  fetchJson,
  type CompileResponse,
  type Drawing,
  type SourceError,
  type SourceNote,
  type SourceWarning,
} from "./api.ts";
import { errorSpan } from "../core/columns.ts";
import { problemPosition } from "../core/problems.ts";
import { problemLines } from "../core/suggestion.ts";
import { createSlowMark } from "../core/slowmark.ts";
import { createTypingHold } from "../core/typinghold.ts";
import { moveCursor } from "./editor.ts";

const DELAY_MS = 300;

function diagnosticRange(state: EditorState, e: SourceError | SourceWarning | SourceNote): { from: number; to: number } {
  const l = state.doc.line(Math.min(Math.max(e.line, 1), state.doc.lines));
  const { start, end } = errorSpan(l.text, e.col, e.length);
  return { from: l.from + start, to: Math.min(l.from + end, state.doc.length) };
}

export type CompileOutcome =
  | { kind: "drawing"; drawings: Drawing[]; warnings: SourceWarning[] }
  | { kind: "error"; errors: SourceError[] }
  | { kind: "offline" };

export interface CompileLoopOptions {
  view: EditorView;
  problems: HTMLElement;
  /** Gets the class "is-stale" while the drawing is out of date. */
  sheet: HTMLElement;
  onDrawings: (drawings: Drawing[]) => void;
  /** Not for a compile that a newer one overtook. */
  onOutcome?: (outcome: CompileOutcome) => void;
  onSlow?: (on: boolean) => void;
}

export interface CompileLoop {
  /** After the user pauses typing. */
  schedule(): void;
  now(): Promise<void>;
}

export function createCompileLoop({
  view,
  problems,
  sheet,
  onDrawings,
  onOutcome = () => {},
  onSlow = () => {},
}: CompileLoopOptions): CompileLoop {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let seq = 0;
  const slow = createSlowMark(onSlow);
  let latest: { errors: SourceError[]; notes: SourceNote[] } = { errors: [], notes: [] };
  const hold = createTypingHold(() => fail(latest.errors));
  let latestDrawing: { drawings: Drawing[]; warnings: SourceWarning[] } = { drawings: [], warnings: [] };
  const warningHold = createTypingHold(() => warn(latestDrawing.warnings), 1);

  const cursorLine = (): number | null =>
    view.hasFocus ? view.state.doc.lineAt(view.state.selection.main.head).number : null;
  view.dispatch({
    effects: StateEffect.appendConfig.of(
      EditorView.updateListener.of((update) => {
        if (!update.docChanged && (update.selectionSet || update.focusChanged)) {
          // Showing errors dispatches, which an update may not do.
          queueMicrotask(() => {
            hold.moved(cursorLine());
            warningHold.moved(cursorLine());
          });
        }
      }),
    ),
  });

  function warn(warnings: SourceWarning[]): void {
    showWarnings(warnings);
    onOutcome({ kind: "drawing", drawings: latestDrawing.drawings, warnings });
  }

  function fail(errors: SourceError[]): void {
    showErrors(errors, latest.notes);
    onOutcome({ kind: "error", errors });
  }

  function listErrors(errors: SourceError[]): void {
    problems.replaceChildren(
      ...errors.map((e) => {
        const li = document.createElement("li");
        li.className = "problem problem-error";
        const button = document.createElement("button");
        button.type = "button";
        const position = problemPosition(e.line, e.col);
        if (position) {
          const pos = document.createElement("span");
          pos.className = "problem-pos";
          pos.textContent = position;
          button.append(pos, " ");
        }
        const [message, hint] = problemLines(e.message, e.suggestion, e.suggestion_line, e.hint);
        button.append(message);
        if (hint) {
          const span = document.createElement("span");
          span.className = "problem-hint";
          span.textContent = hint;
          button.append(span);
        }
        if (position) button.addEventListener("click", () => moveCursor(view, e.line, e.col));
        li.append(button);
        return li;
      }),
    );
  }

  function listWarnings(warnings: SourceWarning[]): void {
    problems.replaceChildren(
      ...warnings.map((w) => {
        const li = document.createElement("li");
        li.className = "problem problem-warning";
        const button = document.createElement("button");
        button.type = "button";
        const position = problemPosition(w.line, w.col);
        if (position) {
          const pos = document.createElement("span");
          pos.className = "problem-pos";
          pos.textContent = position;
          button.append(pos, " ");
        }
        button.append(w.message);
        if (position) button.addEventListener("click", () => moveCursor(view, w.line, w.col));
        li.append(button);
        return li;
      }),
    );
  }

  function showWarnings(warnings: SourceWarning[]): void {
    const { state } = view;
    const diagnostics = warnings
      .filter((w) => w.line > 0)
      .map((w): Diagnostic => ({ ...diagnosticRange(state, w), severity: "warning", message: w.message }));
    view.dispatch(setDiagnostics(state, diagnostics));
    listWarnings(warnings);
  }

  function showErrors(errors: SourceError[], notes: SourceNote[]): void {
    const state = view.state;
    const diagnostics = errors
      .filter((e) => e.line > 0)
      .map((e): Diagnostic => {
        const lines = problemLines(e.message, e.suggestion, e.suggestion_line, e.hint);
        return {
          ...diagnosticRange(state, e),
          severity: "error",
          message: lines.join("\n"),
          renderMessage: () => {
            const text = document.createElement("span");
            text.append(lines[0]);
            if (lines[1]) {
              const hint = document.createElement("span");
              hint.className = "cm-diagnostic-suggestion";
              hint.textContent = lines[1];
              text.append(hint);
            }
            return text;
          },
        };
      });
    // Notes get an underline and a tooltip, but no row, count or announcement.
    for (const n of notes) {
      if (n.line > 0) diagnostics.push({ ...diagnosticRange(state, n), severity: "info", message: n.message });
    }
    view.dispatch(setDiagnostics(state, diagnostics));
    listErrors(errors);
    sheet.classList.add("is-stale");
  }

  async function run(): Promise<void> {
    const mark = slow.start();
    try {
      await compile();
    } finally {
      slow.finish(mark);
    }
  }

  async function compile(): Promise<void> {
    const mine = ++seq;
    const source = view.state.doc.toString();
    let data: CompileResponse;
    try {
      data = await fetchJson<CompileResponse>("/compile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ source }),
      });
    } catch {
      if (mine !== seq) return;
      sheet.classList.add("is-stale");
      onOutcome({ kind: "offline" });
      return;
    }
    if (mine !== seq) return;
    if ("errors" in data) {
      warningHold.sort([], cursorLine());
      latest = { errors: data.errors, notes: data.notes ?? [] };
      const errors = hold.sort(data.errors, cursorLine());
      if (errors) fail(errors);
      return;
    }
    hold.sort([], cursorLine());
    latestDrawing = { drawings: data.drawings, warnings: data.warnings ?? [] };
    sheet.classList.remove("is-stale");
    onDrawings(data.drawings);
    warn(warningHold.sort(latestDrawing.warnings, cursorLine()) ?? []);
  }

  return {
    schedule() {
      hold.typed();
      warningHold.typed();
      clearTimeout(timer);
      timer = setTimeout(run, DELAY_MS);
    },
    now() {
      hold.replaced();
      warningHold.replaced();
      clearTimeout(timer);
      return run();
    },
  };
}

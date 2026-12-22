// The compile loop: 300 ms after the last edit the source goes to POST /compile.
// A sequence number drops answers that a newer request has overtaken. Errors become
// lint diagnostics in the editor and entries in the problem list; their notes are
// diagnostics only. The last good drawing stays on the sheet, dimmed, until the
// source compiles again.
import type { EditorState } from "@codemirror/state";
import type { EditorView } from "@codemirror/view";
import { setDiagnostics, type Diagnostic } from "@codemirror/lint";
import {
  fetchJson,
  type CompileResponse,
  type DiagramSummary,
  type SourceError,
  type SourceNote,
  type SourceWarning,
} from "./api.ts";
import { errorSpan } from "../core/columns.ts";
import { problemPosition } from "../core/problems.ts";
import { problemLines } from "../core/suggestion.ts";
import { createSlowMark } from "../core/slowmark.ts";
import { moveCursor } from "./editor.ts";

const DELAY_MS = 300;

function diagnosticRange(state: EditorState, e: SourceError | SourceNote): { from: number; to: number } {
  const l = state.doc.line(Math.min(Math.max(e.line, 1), state.doc.lines));
  const { start, end } = errorSpan(l.text, e.col, e.length);
  return { from: l.from + start, to: Math.min(l.from + end, state.doc.length) };
}

/** What one compile ended in; the page maps it to its own state. */
export type CompileOutcome =
  | { kind: "drawing"; svg: string; summary: DiagramSummary | null; warnings: SourceWarning[] }
  | { kind: "error"; errors: SourceError[] }
  | { kind: "offline" };

export interface CompileLoopOptions {
  view: EditorView;
  problems: HTMLElement;
  /** Gets the class "is-stale" while the drawing is out of date. */
  sheet: HTMLElement;
  onDrawing: (svg: string, summary: DiagramSummary | null) => void;
  /** Runs after every compile that was not overtaken by a newer one. */
  onOutcome?: (outcome: CompileOutcome) => void;
  /** Turns the slow-render mark on and off (core/slowmark.ts). */
  onSlow?: (on: boolean) => void;
}

export interface CompileLoop {
  /** Compile after the user pauses typing. */
  schedule(): void;
  /** Compile right away (on load, open and reset). */
  now(): Promise<void>;
}

export function createCompileLoop({
  view,
  problems,
  sheet,
  onDrawing,
  onOutcome = () => {},
  onSlow = () => {},
}: CompileLoopOptions): CompileLoop {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let seq = 0;
  const slow = createSlowMark(onSlow);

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
        const label = document.createElement("span");
        label.className = "problem-pos";
        label.textContent = "Warning";
        button.append(label, " ", w.message);
        if (w.line > 0) button.addEventListener("click", () => moveCursor(view, w.line, w.col));
        li.append(button);
        return li;
      }),
    );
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
      showErrors(data.errors, data.notes ?? []);
      onOutcome({ kind: "error", errors: data.errors });
      return;
    }
    view.dispatch(setDiagnostics(view.state, []));
    listWarnings(data.warnings ?? []);
    sheet.classList.remove("is-stale");
    onDrawing(data.svg, data.summary ?? null);
    onOutcome({ kind: "drawing", svg: data.svg, summary: data.summary ?? null, warnings: data.warnings ?? [] });
  }

  return {
    schedule() {
      clearTimeout(timer);
      timer = setTimeout(run, DELAY_MS);
    },
    now() {
      clearTimeout(timer);
      return run();
    },
  };
}

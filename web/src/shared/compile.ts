// The compile loop: 300 ms after the last edit the source goes to POST /compile.
// A sequence number drops answers that a newer request has overtaken. Errors become
// lint diagnostics in the editor and entries in the problem list; the last good
// drawing stays on the sheet, dimmed, until the source compiles again.
import type { EditorState } from "@codemirror/state";
import type { EditorView } from "@codemirror/view";
import { setDiagnostics, type Diagnostic } from "@codemirror/lint";
import { fetchJson, type CompileResponse, type DiagramSummary, type SourceError } from "./api.ts";
import { moveCursor, offsetAt } from "./editor.ts";

const DELAY_MS = 300;

/** The word at `from`, so the squiggle covers the whole offending token. */
function diagnosticRange(state: EditorState, line: number, col: number): { from: number; to: number } {
  let from = offsetAt(state, line, col);
  const end = state.doc.lineAt(from).to;
  let to = from;
  while (to < end && !" \t".includes(state.doc.sliceString(to, to + 1))) to += 1;
  if (to === from) {
    // At the end of a line (or the file): mark the character before it.
    if (from > state.doc.lineAt(from).from) from -= 1;
    else to = Math.min(from + 1, state.doc.length);
  }
  return { from, to };
}

const plural = (n: number, word: string): string => `${n} ${word}${n === 1 ? "" : "s"}`;

/** What one compile ended in; the page maps it to its own state. */
export type CompileOutcome =
  | { kind: "drawing"; svg: string; summary: DiagramSummary | null; warnings: string[] }
  | { kind: "error"; errors: SourceError[] }
  | { kind: "offline" };

export interface CompileLoopOptions {
  view: EditorView;
  /** Optional status line; a page that shows state another way leaves it out. */
  status?: HTMLElement | null;
  problems: HTMLElement;
  /** Gets the class "is-stale" while the drawing is out of date. */
  sheet: HTMLElement;
  onDrawing: (svg: string, summary: DiagramSummary | null) => void;
  /** Runs after every compile that was not overtaken by a newer one. */
  onOutcome?: (outcome: CompileOutcome) => void;
}

export interface CompileLoop {
  /** Compile after the user pauses typing. */
  schedule(): void;
  /** Compile right away (on load, open and reset). */
  now(): Promise<void>;
}

type StatusState = "busy" | "ok" | "error" | "offline";

export function createCompileLoop({
  view,
  status = null,
  problems,
  sheet,
  onDrawing,
  onOutcome = () => {},
}: CompileLoopOptions): CompileLoop {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let seq = 0;

  function setStatus(text: string, state: StatusState): void {
    if (!status) return;
    status.replaceChildren(text);
    status.dataset.state = state;
  }

  function listErrors(errors: SourceError[]): void {
    problems.replaceChildren(
      ...errors.map((e) => {
        const li = document.createElement("li");
        li.className = "problem problem-error";
        const button = document.createElement("button");
        button.type = "button";
        const pos = document.createElement("span");
        pos.className = "problem-pos";
        pos.textContent = `${e.line}:${e.col}`;
        button.append(pos, " ", e.message);
        if (e.suggestion) {
          const hint = document.createElement("span");
          hint.className = "problem-hint";
          hint.textContent = `did you mean '${e.suggestion}'?`;
          button.append(hint);
        }
        button.addEventListener("click", () => moveCursor(view, e.line, e.col));
        li.append(button);
        return li;
      }),
    );
  }

  function listWarnings(warnings: string[]): void {
    problems.replaceChildren(
      ...warnings.map((w) => {
        const li = document.createElement("li");
        li.className = "problem problem-warning";
        const label = document.createElement("span");
        label.className = "problem-pos";
        label.textContent = "Warning";
        li.append(label, " ", w);
        return li;
      }),
    );
  }

  function showErrors(errors: SourceError[]): void {
    const state = view.state;
    const diagnostics = errors
      .filter((e) => e.line > 0)
      .map((e): Diagnostic => ({
        ...diagnosticRange(state, e.line, e.col),
        severity: "error",
        message: e.suggestion ? `${e.message}. Did you mean '${e.suggestion}'?` : e.message,
      }));
    view.dispatch(setDiagnostics(state, diagnostics));
    listErrors(errors);
    sheet.classList.add("is-stale");
    setStatus(plural(errors.length, "error"), "error");
  }

  async function run(): Promise<void> {
    const mine = ++seq;
    const source = view.state.doc.toString();
    setStatus("Compiling", "busy");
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
      setStatus("Can't reach the server.", "offline");
      onOutcome({ kind: "offline" });
      return;
    }
    if (mine !== seq) return; // a newer request superseded this one
    if ("errors" in data) {
      showErrors(data.errors);
      onOutcome({ kind: "error", errors: data.errors });
      return;
    }
    view.dispatch(setDiagnostics(view.state, []));
    listWarnings(data.warnings ?? []);
    sheet.classList.remove("is-stale");
    setStatus("Up to date", "ok");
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

// The compile loop: 300 ms after the last edit the source goes to POST /compile.
// A sequence number drops answers that a newer request has overtaken. Errors become
// lint diagnostics in the editor and entries in the problem list; the last good
// drawing stays on the sheet, dimmed, until the source compiles again.
import { setDiagnostics } from "@codemirror/lint";
import { moveCursor, offsetAt } from "./editor.js";

const DELAY_MS = 300;

/** The word at `from`, so the squiggle covers the whole offending token. */
function diagnosticRange(state, line, col) {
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

const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

export function createCompileLoop({ view, status, problems, sheet, onDrawing, onEmpty }) {
  let timer = null;
  let seq = 0;

  function setStatus(text, state, code) {
    status.replaceChildren(text);
    if (code) {
      const c = document.createElement("code");
      c.textContent = code.text;
      status.append(c, code.after);
    }
    status.dataset.state = state;
  }

  function listErrors(errors) {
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

  function listWarnings(warnings) {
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

  function showErrors(errors) {
    const state = view.state;
    const diagnostics = errors
      .filter((e) => e.line > 0)
      .map((e) => ({
        ...diagnosticRange(state, e.line, e.col),
        severity: "error",
        message: e.suggestion ? `${e.message}. Did you mean '${e.suggestion}'?` : e.message,
      }));
    view.dispatch(setDiagnostics(state, diagnostics));
    listErrors(errors);
    sheet.classList.add("is-stale");
    setStatus(plural(errors.length, "error"), "error");
  }

  async function run() {
    const mine = ++seq;
    const source = view.state.doc.toString();
    setStatus("Compiling", "busy");
    let data;
    try {
      const res = await fetch("/compile", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ source }),
      });
      data = await res.json();
    } catch {
      if (mine !== seq) return;
      sheet.classList.add("is-stale");
      setStatus("Can't reach the server. Is ", "offline", { text: "vellum serve", after: " running?" });
      return;
    }
    if (mine !== seq) return; // a newer request superseded this one
    if (data.errors) {
      showErrors(data.errors);
      return;
    }
    view.dispatch(setDiagnostics(view.state, []));
    listWarnings(data.warnings ?? []);
    sheet.classList.remove("is-stale");
    setStatus("Up to date", "ok");
    onDrawing(data.svg, data.summary ?? null);
  }

  return {
    /** Compile after the user pauses typing. */
    schedule() {
      clearTimeout(timer);
      timer = setTimeout(run, DELAY_MS);
    },
    /** Compile right away (on load, open and reset). */
    now() {
      clearTimeout(timer);
      return run();
    },
  };
}

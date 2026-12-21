// Entry point of the playground bundle (/static/dist/playground/main.js): shared
// look, then the page's styles and modules.
import "../shared/base.css";
import "./style.css";
import { Compartment } from "@codemirror/state";
import { EditorView } from "@codemirror/view";
import { createEditor } from "../shared/editor.ts";
import { createCompileLoop, type CompileLoop } from "../shared/compile.ts";
import { createPreview } from "./preview.ts";
import { downloadPng, downloadSvg } from "./export.ts";
import { createSplit } from "./split.ts";
import { createFiles, type Files } from "./files.ts";
import { createCheatSheet } from "./cheatsheet.ts";
import { createMenu } from "./menu.ts";
import { createLayout } from "./layout.ts";
import { byId, required } from "../shared/dom.ts";
import { playgroundTitle } from "../core/title.ts";
import { percent, type Insets } from "../core/zoom.ts";
import { INITIAL_VIEW, isDrawn, nextView, type Outcome, type ViewState } from "../core/viewstate.ts";
import { errorLineNumbers } from "./errorlines.ts";

// /example sends only the source; this is the name of the file it comes from.
const EXAMPLE_NAME = "mangahub.c4";
// Fit keeps the drawing this far from the chrome around it.
const DESKTOP_INSETS: Insets = { top: 72, right: 24, bottom: 72, left: 24 };
const PHONE_GAP = 18;
const PHONE_SIDE = 20;

const body = document.body;
const onClick = (el: HTMLElement, fn: () => unknown): void => el.addEventListener("click", () => void fn());

// The editor reports changes to the files and the compile loop, which both need
// the editor first; they are wired up right after it.
let files: Files | undefined;
let loop: CompileLoop | undefined;

/** Exports are named after the file: mangahub.c4 gives mangahub.svg. */
const baseName = (): string => (files?.name ?? "").replace(/\.[^.]*$/, "") || "diagram";

const sheet = byId("sheet");
const viewport = required(sheet, ".sheet-viewport");
const topPill = required(document, ".top-pill");
const toggle = byId("view-toggle");

const layout = createLayout(body, toggle, () => {
  if (preview.svg) requestAnimationFrame(() => preview.fit());
});

/** On phones the drawing fills the screen and Fit keeps it between the two bars. */
function fitInsets(): Insets {
  if (!layout.phone.matches) return DESKTOP_INSETS;
  const area = viewport.getBoundingClientRect();
  return {
    top: topPill.getBoundingClientRect().bottom - area.top + PHONE_GAP,
    right: PHONE_SIDE,
    bottom: area.bottom - toggle.getBoundingClientRect().top + PHONE_GAP,
    left: PHONE_SIDE,
  };
}

const preview = createPreview(sheet, { insets: fitInsets });
const zoomLevel = byId("zoom-actual");
preview.onView((scale) => {
  zoomLevel.textContent = percent(scale);
});
onClick(byId("zoom-out"), preview.zoomOut);
onClick(byId("zoom-in"), preview.zoomIn);
onClick(zoomLevel, preview.actualSize);
onClick(byId("zoom-fit"), preview.fit);

const exportButton = byId("export");
createMenu(exportButton, byId("export-menu"));
onClick(byId("download-svg"), () => preview.svg && downloadSvg(preview.svg, baseName()));
onClick(byId("download-png"), () => preview.svg && downloadPng(preview.svg, baseName()));

// The page's state after each compile (core/viewstate.ts), shown through
// body[data-view], Export, the red dot on Code and the two live regions.
const status = byId("status");
const canvas = required(sheet, ".sheet-canvas");
const codeDotLabel = byId("code-dot-label");
const problemCount = byId("problem-count");
const problems = (n: number): string => (n === 1 ? "1 problem" : `${n} problems`);
let state: ViewState = INITIAL_VIEW;

function show(outcome: Outcome): void {
  state = nextView(state, outcome);
  body.dataset.view = state.view;
  exportButton.setAttribute("aria-disabled", String(!state.exportEnabled));
  sheet.classList.toggle("is-stale", state.drawingDimmed);
  canvas.hidden = !state.hasDrawing;
  body.toggleAttribute("data-code-dot", state.codeDot !== null);
  codeDotLabel.textContent =
    state.codeDot === "offline" ? ` ${codeDotLabel.dataset.offline ?? ""}` : state.codeDot ? ` ${problems(state.errorCount)}` : "";
  status.textContent = state.view === "offline" ? (status.dataset.offline ?? "") : "";
  if (state.announce !== null) problemCount.textContent = state.announce ? problems(state.announce) : "";
}
exportButton.setAttribute("aria-disabled", "true");

createSplit(body, byId("divider"));

// The bars a phone's syntax sheet covers leave the tab order while it is open.
const covered = [toggle, required(document, ".tools")];
createCheatSheet(byId("cheatsheet"), byId("syntax"), (open) => {
  if (open) body.dataset.panel = "syntax";
  else delete body.dataset.panel;
  for (const el of covered) el.inert = open && layout.phone.matches;
});

// Code lines wrap on phones; the compartment switches it when the window changes.
const wrapping = new Compartment();
const wrap = (): ReturnType<Compartment["of"]> => wrapping.of(layout.phone.matches ? EditorView.lineWrapping : []);
const editor = createEditor(byId("editor"), {
  extensions: [wrap(), errorLineNumbers],
  lintGutter: false,
  onChange: (text) => {
    files?.autosave(text);
    loop?.schedule();
  },
});
// CodeMirror draws no focus ring; the editor card shows one when the keyboard
// brought focus there (a click shows the caret instead).
let keyboard = false;
document.addEventListener("keydown", () => (keyboard = true), true);
document.addEventListener("pointerdown", () => (keyboard = false), true);
const sourceCard = required(document, ".source");
editor.contentDOM.addEventListener("focus", () => sourceCard.classList.toggle("keyboard-focus", keyboard));
editor.contentDOM.addEventListener("blur", () => sourceCard.classList.remove("keyboard-focus"));
layout.phone.addEventListener("change", () => {
  editor.dispatch({ effects: wrapping.reconfigure(layout.phone.matches ? EditorView.lineWrapping : []) });
});

const compileLoop = createCompileLoop({
  view: editor,
  problems: byId("problems"),
  sheet,
  onDrawing: (svg, summary) => preview.show(svg, isDrawn(summary)),
  onOutcome: (outcome) =>
    show(
      outcome.kind === "drawing"
        ? { kind: "drawing", drawn: isDrawn(outcome.summary) }
        : outcome.kind === "error"
          ? { kind: "error", count: outcome.errors.length }
          : outcome,
    ),
});
loop = compileLoop;

const sourceFiles = createFiles({
  view: editor,
  input: byId<HTMLInputElement>("open-input"),
  exampleName: EXAMPLE_NAME,
  onName: (name) => {
    document.title = playgroundTitle(name);
  },
  onReplaced: () => {
    preview.fitNext();
    void compileLoop.now();
  },
});
files = sourceFiles;

// Without the server the example cannot load: the unreachable line shows instead.
const resetToExample = (): Promise<void> => sourceFiles.resetToExample().catch(() => show({ kind: "offline" }));
const actions: Record<string, () => unknown> = {
  open: sourceFiles.open,
  save: sourceFiles.save,
  reset: resetToExample,
};
for (const [id, action] of Object.entries(actions)) onClick(byId(id), action);

// On phones the file actions, Docs and GitHub live in the More menu.
const moreMenu = byId("more-menu");
createMenu(byId("more"), moreMenu);
for (const item of moreMenu.querySelectorAll<HTMLElement>("[data-action]")) {
  const action = actions[item.dataset.action ?? ""];
  if (action) onClick(item, action);
}

onClick(byId("load-example"), resetToExample);
onClick(byId("retry"), compileLoop.now);

void sourceFiles.restore().then(() => compileLoop.now());

document.documentElement.dataset.ready = "true";

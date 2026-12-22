import "../shared/base.css";
import "../shared/tabs.css";
import "./style.css";
import { Compartment } from "@codemirror/state";
import { EditorView } from "@codemirror/view";
import { createEditor } from "../shared/editor.ts";
import { createCompileLoop, type CompileLoop } from "../shared/compile.ts";
import { createRenderMark } from "../shared/rendermark.ts";
import { createPreview } from "./preview.ts";
import { canCopyImage, canCopyText, copyPng, copySvg, copyText, downloadPng, downloadSvg } from "./export.ts";
import { createSplit } from "./split.ts";
import { createPresent } from "./present.ts";
import { createFiles, type Files } from "./files.ts";
import { createCheatSheet } from "./cheatsheet.ts";
import { createMenu } from "./menu.ts";
import { createLayout } from "./layout.ts";
import { byId, required } from "../shared/dom.ts";
import { playgroundTitle } from "../core/title.ts";
import type { Insets } from "../core/zoom.ts";
import { INITIAL_VIEW, isDrawn, nextView, type Outcome, type ViewState } from "../core/viewstate.ts";
import { shareHash, sourceFromHash, viewFromHash } from "../core/share.ts";
import { platformOf, shortcutFor, type Shortcut } from "../core/shortcuts.ts";
import { keepsMenuOpen } from "../core/menuitems.ts";
import { problemsLabel } from "../core/problems.ts";
import { exportName, openKey, viewTabs } from "../core/views.ts";
import { createProblemsHeader } from "./problems.ts";
import { createViewTabs } from "./viewtabs.ts";
import type { Drawing } from "../shared/api.ts";
import { createFileTab } from "./filetab.ts";
import { cursorLabel } from "../core/cursor.ts";

// /example sends only the source; this is the name of the file it comes from.
const EXAMPLE_NAME = "mangahub.c4";
// Fit keeps the drawing this far from the chrome around it.
const DESKTOP_INSETS: Insets = { top: 72, right: 24, bottom: 72, left: 24 };
const PHONE_GAP = 18;
const PHONE_SIDE = 20;
// A shared link carries only the source; it opens under this name.
const SHARED_NAME = "diagram.c4";
// "Copied" shows this long after Share or a copy.
const COPIED_MS = 2000;
// Arrow keys pan this far, and further with Shift.
const PAN_STEP = 40;
const PAN_FAR = 200;

const body = document.body;
const onClick = (el: HTMLElement, fn: () => unknown): void => el.addEventListener("click", () => void fn());

// The editor reports changes to the files and the compile loop, which both need
// the editor first; they are wired up right after it.
let files: Files | undefined;
let loop: CompileLoop | undefined;

const sheet = byId("sheet");
const viewport = required(sheet, ".sheet-viewport");
const topPill = required(document, ".top-pill");
const toggle = byId("view-toggle");
const tabsBar = byId("views");

const layout = createLayout(body, toggle, () => {
  if (preview.svg) requestAnimationFrame(() => preview.fit());
});

/** On phones the drawing fills the screen and Fit keeps it between the two bars. */
function fitInsets(): Insets {
  if (!layout.phone.matches) return DESKTOP_INSETS;
  const area = viewport.getBoundingClientRect();
  const above = tabsBar.hidden ? topPill : tabsBar;
  return {
    top: above.getBoundingClientRect().bottom - area.top + PHONE_GAP,
    right: PHONE_SIDE,
    bottom: area.bottom - toggle.getBoundingClientRect().top + PHONE_GAP,
    left: PHONE_SIDE,
  };
}

const preview = createPreview(sheet, { insets: fitInsets });
onClick(byId("zoom-out"), preview.zoomOut);
onClick(byId("zoom-in"), preview.zoomIn);
onClick(byId("zoom-fit"), preview.fit);

const keepOpen = (item: HTMLElement): boolean => keepsMenuOpen(item.id || item.dataset.action || "");
const downloadMenu = createMenu(byId("download"), byId("download-menu"), keepOpen);
const examplesMenu = byId("examples-menu");
createMenu(byId("examples"), examplesMenu);
const moreMenu = byId("more-menu");
createMenu(byId("more"), moreMenu, keepOpen);
// The drawing's items, in the Download menu and the phone More menu; without a drawing they are disabled.
const drawingItems = [
  ...["download-svg", "download-png", "copy-png", "copy-svg"].map((id) => byId(id)),
  ...moreMenu.querySelectorAll<HTMLElement>(
    '[data-action="download-svg"], [data-action="download-png"], [data-action="copy-png"], [data-action="copy-svg"]',
  ),
];

// The page's state after each compile (core/viewstate.ts), shown through
// body[data-view], the drawing's download items, the red dot on Code and the two live regions.
const status = byId("status");
const canvas = required(sheet, ".sheet-canvas");
const codeDotLabel = byId("code-dot-label");
const presentButton = byId("present");
const problemCount = byId("problem-count");
const problemsHeader = createProblemsHeader(byId("problems-panel"));
let state: ViewState = INITIAL_VIEW;

function show(outcome: Outcome): void {
  state = nextView(state, outcome);
  body.dataset.view = state.view;
  for (const item of drawingItems) {
    if (!item.dataset.noClipboard) item.setAttribute("aria-disabled", String(!state.exportEnabled));
  }
  sheet.classList.toggle("is-stale", state.drawingDimmed);
  canvas.hidden = !state.hasDrawing;
  presentButton.setAttribute("aria-disabled", String(!state.hasDrawing));
  body.toggleAttribute("data-code-dot", state.codeDot !== null);
  codeDotLabel.textContent =
    state.codeDot === "offline" ? ` ${codeDotLabel.dataset.offline ?? ""}` : state.codeDot ? ` ${problemsLabel(state.errorCount)}` : "";
  status.textContent = state.view === "offline" ? (status.dataset.offline ?? "") : "";
  if (state.announce !== null) problemCount.textContent = state.announce ? problemsLabel(state.announce) : "";
  problemsHeader.update(state.errorCount);
}
for (const item of [...drawingItems, presentButton]) item.setAttribute("aria-disabled", "true");

// The drawings of the last good compile, and the open one (core/views.ts).
let drawings: Drawing[] = [];
let open: Drawing | undefined;

function openDrawing(key: string): void {
  const next = drawings.find((drawing) => drawing.key === key);
  if (!next) return;
  if (next.key !== open?.key) preview.fitNext();
  open = next;
  const tabs = viewTabs(drawings, tabsBar.dataset.components ?? "");
  body.toggleAttribute("data-views", tabs.length > 0);
  viewTabsBar.show(tabs, key);
  viewport.setAttribute("role", tabs.length ? "tabpanel" : "group");
  if (viewTabsBar.selected && tabs.length) viewport.setAttribute("aria-labelledby", viewTabsBar.selected.id);
  else viewport.removeAttribute("aria-labelledby");
  preview.show(next.svg, isDrawn(next.summary));
}

const viewTabsBar = createViewTabs(tabsBar, viewport, (key) => {
  if (key === open?.key) return;
  openDrawing(key);
  show({ kind: "switched", drawn: open !== undefined && isDrawn(open.summary) });
});

/** The drawing a shared link asked for, until its source compiles. */
let linked: string | null | undefined;

function showDrawings(next: Drawing[]): void {
  const chosen = linked === undefined ? (open?.key ?? null) : linked;
  linked = undefined;
  drawings = next;
  const key = openKey(next, chosen);
  if (key !== null) openDrawing(key);
}

/** Exports are named as `vellum build` names them: mangahub-context-mangahub.svg, or shop.svg. */
const baseName = (): string => exportName(files?.name ?? "", open?.key ?? "", drawings.length);

createSplit(body, byId("divider"));
const present = createPresent(body, presentButton, byId("present-exit"), viewport, {
  ready: () => state.hasDrawing,
  onChange: () => {
    cheatSheet.setOpen(false);
    requestAnimationFrame(() => preview.fit());
  },
});

// The bars a phone's syntax sheet covers leave the tab order while it is open; it
// reaches up to the tabs only when the phone is held sideways.
const SHORT_QUERY = "(max-height: 499px)";
const covered = [toggle, required(document, ".tools")];
const cheatSheet = createCheatSheet(byId("cheatsheet"), byId("syntax"), (open) => {
  if (open) body.dataset.panel = "syntax";
  else delete body.dataset.panel;
  for (const el of covered) el.inert = open && layout.phone.matches;
  tabsBar.inert = open && window.matchMedia(SHORT_QUERY).matches;
});

// Code lines wrap on phones; the compartment switches it when the window changes.
const wrapping = new Compartment();
const wrap = (): ReturnType<Compartment["of"]> => wrapping.of(layout.phone.matches ? EditorView.lineWrapping : []);
// The status bar's "Ln 12, Col 18" follows the main cursor; it is not announced.
const cursorPosition = byId("cursor-position");
const showCursor = EditorView.updateListener.of((update) => {
  if (!update.selectionSet && !update.docChanged) return;
  const head = update.state.selection.main.head;
  const line = update.state.doc.lineAt(head);
  cursorPosition.textContent = cursorLabel(line.number, line.text, head - line.from);
});
const editor = createEditor(byId("editor"), {
  extensions: [wrap(), showCursor],
  lineWord: byId("editor").dataset.lineWord ?? "",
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
  present.exit();
  editor.dispatch({ effects: wrapping.reconfigure(layout.phone.matches ? EditorView.lineWrapping : []) });
});

const compileLoop = createCompileLoop({
  view: editor,
  problems: byId("problems"),
  sheet,
  onDrawings: showDrawings,
  onSlow: createRenderMark(sheet, sheet.dataset.busy),
  onOutcome: (outcome) =>
    show(
      outcome.kind === "drawing"
        ? { kind: "drawing", drawn: open !== undefined && isDrawn(open.summary) }
        : outcome.kind === "error"
          ? { kind: "error", count: outcome.errors.length }
          : outcome,
    ),
});
loop = compileLoop;

const fileTab = createFileTab(required(document, ".file-tab"), (name) => files?.rename(name));
const sourceFiles = createFiles({
  view: editor,
  input: byId<HTMLInputElement>("open-input"),
  exampleName: EXAMPLE_NAME,
  onName: (name) => {
    document.title = playgroundTitle(name);
    fileTab.show(name);
  },
  onReplaced: () => {
    preview.fitNext();
    void compileLoop.now();
  },
});
files = sourceFiles;
fileTab.show(sourceFiles.name);

// Without the server the example cannot load: the unreachable line shows instead.
const resetToExample = (): Promise<void> => sourceFiles.resetToExample().catch(() => show({ kind: "offline" }));
const actions: Record<string, () => unknown> = {
  open: sourceFiles.open,
  save: sourceFiles.save,
  "download-svg": () => state.exportEnabled && preview.svg && downloadSvg(preview.svg, baseName()),
  "download-png": () => state.exportEnabled && preview.svg && downloadPng(preview.svg, baseName()),
};
for (const [id, action] of Object.entries(actions)) onClick(byId(id), action);

// On phones the file actions, the examples, Docs and GitHub live in the More menu.
for (const item of moreMenu.querySelectorAll<HTMLElement>("[data-action]")) {
  const action = actions[item.dataset.action ?? ""];
  if (action) onClick(item, action);
}

// An example replaces the source and the name as one undoable change.
for (const item of [...examplesMenu.querySelectorAll<HTMLElement>("[data-example]"), ...moreMenu.querySelectorAll<HTMLElement>("[data-example]")]) {
  onClick(item, () => sourceFiles.loadExample(item.dataset.example ?? "").catch(() => show({ kind: "offline" })));
}

onClick(byId("load-example"), resetToExample);

// Share, Copy PNG and Copy SVG. Each builds its
// clipboard write inside the click, so Safari keeps the click's permission.
const shareButton = byId("share");
const shareIdle = required(shareButton, ".share-idle");
const shareDone = required(shareButton, ".share-done");
const copiedRegion = byId("copied");
let copiedTimer: number | undefined;
let copiedItem: HTMLElement | null = null;

function clearCopied(): void {
  copiedRegion.textContent = "";
  shareIdle.hidden = false;
  shareDone.hidden = true;
  copiedItem?.removeAttribute("data-copied");
  copiedItem = null;
}

/**
 * "Copied" for two seconds in the polite live region and on the control that was
 * clicked: the Share button, or a menu item (which kept its menu open for it).
 * A shortcut has no control, so only the live region speaks.
 */
function showCopied(control: HTMLElement | null): void {
  window.clearTimeout(copiedTimer);
  clearCopied();
  // A fresh text node, so the same word is announced again on a second copy.
  requestAnimationFrame(() => (copiedRegion.textContent = copiedRegion.dataset.copied ?? ""));
  if (control === shareButton) {
    shareIdle.hidden = true;
    shareDone.hidden = false;
  } else if (control) {
    copiedItem = control;
    control.setAttribute("data-copied", "");
  }
  copiedTimer = window.setTimeout(clearCopied, COPIED_MS);
}

const shareUrl = async (): Promise<string> =>
  `${location.origin}${location.pathname}${await shareHash(editor.state.doc.toString(), drawings.length > 1 ? open?.key : null)}`;

const copiers = {
  share: { enabled: canCopyText, copy: () => copyText(shareUrl()) },
  "copy-png": { enabled: canCopyImage, copy: () => (preview.svg ? copyPng(preview.svg) : null) },
  "copy-svg": { enabled: canCopyText, copy: () => (preview.svg ? copySvg(preview.svg) : null) },
};
type Copier = keyof typeof copiers;

function copy(which: Copier, control: HTMLElement | null = null): void {
  const copier = copiers[which];
  if (!copier.enabled()) return;
  if (which !== "share" && !state.exportEnabled) return;
  copier
    .copy()
    ?.then(() => showCopied(control))
    .catch(() => undefined);
}

const copyControls: [HTMLElement, Copier][] = [
  [shareButton, "share"],
  [byId("copy-png"), "copy-png"],
  [byId("copy-svg"), "copy-svg"],
];
for (const which of ["copy-png", "copy-svg"] as const) {
  const item = moreMenu.querySelector<HTMLElement>(`[data-action="${which}"]`);
  if (item) copyControls.push([item, which]);
}
for (const [control, which] of copyControls) {
  // Without a secure context there is no clipboard: the control stays, disabled.
  if (!copiers[which].enabled()) {
    control.setAttribute("aria-disabled", "true");
    control.dataset.noClipboard = "true";
  }
  control.addEventListener("click", () => copy(which, control));
}

// Keyboard shortcuts (core/shortcuts.ts). A capture listener on the window runs
// before CodeMirror's keymap and the browser's own Ctrl+O and Ctrl+S.
const nav = navigator as Navigator & { userAgentData?: { platform?: string } };
const platform = platformOf(nav.userAgentData?.platform || navigator.platform);

function toggleSyntax(): void {
  const open = !cheatSheet.isOpen;
  const panel = byId("cheatsheet");
  const inside = panel.contains(document.activeElement);
  cheatSheet.setOpen(open);
  if (open) required(panel, ".cs-body").focus();
  else if (inside) byId("syntax").focus();
}

function run(shortcut: Shortcut): void {
  switch (shortcut.action) {
    case "open":
      return sourceFiles.open();
    case "save":
      return sourceFiles.save();
    case "download":
      if (!present.on && !downloadMenu.isOpen) downloadMenu.open();
      return;
    case "copy-png":
      return copy("copy-png");
    case "zoom-in":
      return preview.zoomIn();
    case "zoom-out":
      return preview.zoomOut();
    case "zoom-actual":
      return preview.actualSize();
    case "fit":
      return preview.fit();
    case "syntax":
      return present.on ? undefined : toggleSyntax();
    case "pan": {
      const step = shortcut.far ? PAN_FAR : PAN_STEP;
      return preview.panBy(-shortcut.x * step, -shortcut.y * step);
    }
  }
}

const REPEATABLE = new Set<Shortcut["action"]>(["zoom-in", "zoom-out", "pan"]);
window.addEventListener(
  "keydown",
  (event) => {
    if (event.isComposing) return;
    const shortcut = shortcutFor({
      code: event.code,
      key: event.key,
      ctrl: event.ctrlKey,
      meta: event.metaKey,
      shift: event.shiftKey,
      alt: event.altKey,
      focus: document.activeElement === viewport ? "drawing" : "elsewhere",
      platform,
    });
    if (!shortcut) return;
    event.preventDefault();
    if (event.repeat && !REPEATABLE.has(shortcut.action)) return;
    run(shortcut);
  },
  true,
);
onClick(byId("retry"), compileLoop.now);

// A share link (#s=) loads its source over the restored one as one undoable
// change, then leaves the address, so a reload keeps the edits made after it.
async function openSharedLink(): Promise<boolean> {
  if (!new URLSearchParams(location.hash.slice(1)).has("s")) return false;
  const view = viewFromHash(location.hash);
  const shared = await sourceFromHash(location.hash);
  history.replaceState(history.state, "", location.pathname + location.search);
  if (shared === null) return false;
  linked = view;
  sourceFiles.replace(shared, SHARED_NAME);
  return true;
}

void sourceFiles
  .restore()
  .then(openSharedLink)
  .then((opened) => {
    if (!opened) void compileLoop.now();
  });
window.addEventListener("hashchange", () => void openSharedLink());

document.documentElement.dataset.ready = "true";

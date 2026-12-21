// Entry point of the playground bundle (/static/dist/playground/main.js): shared
// look, then the page's styles and modules.
import "../shared/base.css";
import "./style.css";
import { createEditor } from "../shared/editor.ts";
import { createCompileLoop, type CompileLoop } from "../shared/compile.ts";
import { createPreview } from "./preview.ts";
import { createTitleBlock } from "./titleblock.ts";
import { downloadPng, downloadSvg } from "./export.ts";
import { createSplit } from "./split.ts";
import { createFiles, type Files } from "./files.ts";
import { createCheatSheet } from "./cheatsheet.ts";
import { byId } from "../shared/dom.ts";
import { playgroundTitle } from "../core/title.ts";

// /example sends only the source; this is the name of the file it comes from.
const EXAMPLE_NAME = "mangahub.c4";

const onClick = (id: string, fn: () => unknown): void => byId(id).addEventListener("click", () => void fn());

// The editor reports changes to the files and the compile loop, which both need
// the editor first; they are wired up right after it.
let files: Files | undefined;
let loop: CompileLoop | undefined;

/** Exports are named after the file: mangahub.c4 gives mangahub.svg. */
const baseName = (): string => (files?.name ?? "").replace(/\.[^.]*$/, "") || "diagram";

const sheet = byId("sheet");
const preview = createPreview(sheet);
const titleBlock = createTitleBlock(byId("title-block"));
preview.onView(titleBlock.setZoom);
onClick("zoom-out", preview.zoomOut);
onClick("zoom-in", preview.zoomIn);
onClick("zoom-actual", preview.actualSize);
onClick("zoom-fit", preview.fit);
onClick("download-svg", () => preview.svg && downloadSvg(preview.svg, baseName()));
onClick("download-png", () => preview.svg && downloadPng(preview.svg, baseName()));

createSplit(byId("workspace"), byId("divider"));
createCheatSheet(byId("cheatsheet"), byId("syntax"));

const editor = createEditor(byId("editor"), {
  onChange: (text) => {
    files?.autosave(text);
    loop?.schedule();
  },
});

const compileLoop = createCompileLoop({
  view: editor,
  status: byId("status"),
  problems: byId("problems"),
  sheet,
  onDrawing: (svg, summary) => {
    preview.show(svg, summary);
    titleBlock.setSummary(summary);
  },
});
loop = compileLoop;

const sourceFiles = createFiles({
  view: editor,
  input: byId<HTMLInputElement>("open-input"),
  exampleName: EXAMPLE_NAME,
  onName: (name) => {
    titleBlock.setName(name);
    document.title = playgroundTitle(name);
  },
  onReplaced: () => {
    preview.fitNext();
    void compileLoop.now();
  },
});
files = sourceFiles;
onClick("open", sourceFiles.open);
onClick("save", sourceFiles.save);
onClick("reset", sourceFiles.resetToExample);

void sourceFiles.restore().then(() => compileLoop.now());

document.documentElement.dataset.ready = "true";

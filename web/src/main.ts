// Entry point of the playground bundle: fonts, styles, then the page's modules.
import "@fontsource/overpass/latin-400.css";
import "@fontsource/overpass/latin-700.css";
import "@fontsource/overpass-mono/latin-400.css";
import "@fontsource/overpass-mono/latin-700.css";
import "./style.css";
import { createEditor } from "./editor";
import { createCompileLoop, type CompileLoop } from "./compile";
import { createPreview } from "./preview";
import { createTitleBlock } from "./titleblock";
import { downloadPng, downloadSvg } from "./export";
import { createSplit } from "./split";
import { createFiles, type Files } from "./files";
import { createCheatSheet } from "./cheatsheet";
import { byId } from "./dom";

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
  onName: titleBlock.setName,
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

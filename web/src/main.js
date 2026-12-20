// Entry point of the playground bundle: fonts, styles, then the page's modules.
import "@fontsource/overpass/latin-400.css";
import "@fontsource/overpass/latin-700.css";
import "@fontsource/overpass-mono/latin-400.css";
import "@fontsource/overpass-mono/latin-700.css";
import "./style.css";
import { createEditor } from "./editor.js";
import { createCompileLoop } from "./compile.js";
import { createPreview } from "./preview.js";
import { createTitleBlock } from "./titleblock.js";
import { downloadPng, downloadSvg } from "./export.js";
import { createSplit } from "./split.js";
import { createFiles } from "./files.js";
import { createCheatSheet } from "./cheatsheet.js";

const $ = (id) => document.getElementById(id);

// /example sends only the source; this is the name of the file it comes from.
const EXAMPLE_NAME = "mangahub.c4";

let files = null;
/** Exports are named after the file: mangahub.c4 gives mangahub.svg. */
const baseName = () => files.name.replace(/\.[^.]*$/, "") || "diagram";

const sheet = $("sheet");
const preview = createPreview(sheet);
const titleBlock = createTitleBlock($("title-block"));
preview.onView(titleBlock.setZoom);
$("zoom-out").addEventListener("click", preview.zoomOut);
$("zoom-in").addEventListener("click", preview.zoomIn);
$("zoom-actual").addEventListener("click", preview.actualSize);
$("zoom-fit").addEventListener("click", preview.fit);
$("download-svg").addEventListener("click", () => preview.svg && downloadSvg(preview.svg, baseName()));
$("download-png").addEventListener("click", () => preview.svg && downloadPng(preview.svg, baseName()));

createSplit($("workspace"), $("divider"));
createCheatSheet($("cheatsheet"), $("syntax"));

let loop = null;
const editor = createEditor($("editor"), {
  onChange: (text) => {
    files.autosave(text);
    loop.schedule();
  },
});

loop = createCompileLoop({
  view: editor,
  status: $("status"),
  problems: $("problems"),
  sheet,
  onDrawing: (svg, summary) => {
    preview.show(svg, summary);
    titleBlock.setSummary(summary);
  },
});

files = createFiles({
  view: editor,
  input: $("open-input"),
  exampleName: EXAMPLE_NAME,
  onName: titleBlock.setName,
  onReplaced: () => {
    preview.fitNext();
    loop.now();
  },
});
$("open").addEventListener("click", files.open);
$("save").addEventListener("click", files.save);
$("reset").addEventListener("click", files.resetToExample);

files.restore().then(() => loop.now());

document.documentElement.dataset.ready = "true";

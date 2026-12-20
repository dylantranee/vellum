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

const $ = (id) => document.getElementById(id);

// /example sends only the source; this is the name of the file it comes from.
const EXAMPLE_NAME = "mangahub.c4";

const sheet = $("sheet");
const preview = createPreview(sheet);
const titleBlock = createTitleBlock($("title-block"));
titleBlock.setName(EXAMPLE_NAME);
preview.onView(titleBlock.setZoom);
$("zoom-out").addEventListener("click", preview.zoomOut);
$("zoom-in").addEventListener("click", preview.zoomIn);
$("zoom-actual").addEventListener("click", preview.actualSize);
$("zoom-fit").addEventListener("click", preview.fit);

let loop = null;
const editor = createEditor($("editor"), { onChange: () => loop.schedule() });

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

fetch("/example")
  .then((res) => res.json())
  .then(({ source }) => {
    editor.dispatch({ changes: { from: 0, insert: source } });
    loop.now();
  });

document.documentElement.dataset.ready = "true";

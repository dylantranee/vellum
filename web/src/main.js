// Entry point of the playground bundle: fonts, styles, then the page's modules.
import "@fontsource/overpass/latin-400.css";
import "@fontsource/overpass/latin-700.css";
import "@fontsource/overpass-mono/latin-400.css";
import "@fontsource/overpass-mono/latin-700.css";
import "./style.css";
import { createEditor } from "./editor.js";

const editor = createEditor(document.getElementById("editor"));

fetch("/example")
  .then((res) => res.json())
  .then(({ source }) => {
    editor.dispatch({ changes: { from: 0, insert: source } });
  });

document.documentElement.dataset.ready = "true";

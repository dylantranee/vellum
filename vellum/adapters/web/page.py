"""The single static page of the playground: editor, live preview, error list."""

from __future__ import annotations

_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Vellum playground</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; height: 100vh; display: flex; flex-direction: column;
         font-family: Inter, Helvetica, Arial, sans-serif; color: #222; }
  header { padding: 8px 16px; border-bottom: 1px solid #ddd; display: flex;
           align-items: baseline; gap: 16px; }
  header h1 { font-size: 16px; margin: 0; }
  #status { font-size: 13px; color: #777; }
  main { flex: 1; display: flex; min-height: 0; }
  #left { width: 40%; display: flex; flex-direction: column; border-right: 1px solid #ddd; }
  #editor { flex: 1; width: 100%; border: 0; padding: 12px; resize: none; outline: none;
            font: 13px/1.5 ui-monospace, Menlo, Consolas, monospace; tab-size: 2; }
  #errors { margin: 0; padding: 0; list-style: none; max-height: 40%; overflow: auto;
            border-top: 1px solid #ddd; }
  #errors:empty { display: none; }
  #errors li { padding: 8px 12px; border-bottom: 1px solid #f0d0d0; background: #fff5f5;
               font-size: 13px; cursor: pointer; }
  #errors li.warning { background: #fffbea; border-color: #f0e4b0; cursor: default; }
  #errors .pos { font-weight: 600; color: #b42318; margin-right: 6px; }
  #errors li.warning .pos { color: #8a6d00; }
  #errors pre { margin: 4px 0 0; font: 12px/1.4 ui-monospace, Menlo, Consolas, monospace;
                white-space: pre; overflow-x: auto; color: #555; }
  #errors .hint { margin-top: 4px; color: #555; }
  #preview { flex: 1; overflow: auto; padding: 16px; background: #fafafa; }
  #preview.stale { opacity: 0.45; }
  #preview svg { max-width: none; background: #fff; }
</style>
</head>
<body>
<header><h1>Vellum playground</h1><span id="status">ready</span></header>
<main>
  <div id="left">
    <textarea id="editor" spellcheck="false" aria-label="Vellum source"></textarea>
    <ul id="errors" aria-live="polite"></ul>
  </div>
  <div id="preview" aria-label="preview"></div>
</main>
<script>
const EXAMPLE = __EXAMPLE__;
const editor = document.getElementById("editor");
const preview = document.getElementById("preview");
const errors = document.getElementById("errors");
const statusEl = document.getElementById("status");
let timer = null;
let seq = 0;

editor.value = EXAMPLE;

function item(cls, pos, message, snippet, suggestion) {
  const li = document.createElement("li");
  if (cls) li.className = cls;
  const p = document.createElement("span");
  p.className = "pos";
  p.textContent = pos;
  li.appendChild(p);
  li.appendChild(document.createTextNode(message));
  if (snippet) {
    const pre = document.createElement("pre");
    pre.textContent = snippet;
    li.appendChild(pre);
  }
  if (suggestion) {
    const hint = document.createElement("div");
    hint.className = "hint";
    hint.textContent = "did you mean '" + suggestion + "'?";
    li.appendChild(hint);
  }
  return li;
}

function goTo(line, col) {
  const lines = editor.value.split("\\n");
  let offset = 0;
  for (let i = 0; i < line - 1 && i < lines.length; i++) offset += lines[i].length + 1;
  offset += Math.max(0, col - 1);
  editor.focus();
  editor.setSelectionRange(offset, offset);
}

async function compile() {
  const mine = ++seq;
  statusEl.textContent = "compiling...";
  let data;
  try {
    const res = await fetch("/compile", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({source: editor.value}),
    });
    data = await res.json();
  } catch (e) {
    if (mine !== seq) return;
    statusEl.textContent = "server unreachable";
    preview.classList.add("stale");
    return;
  }
  if (mine !== seq) return;  // a newer request superseded this one
  errors.replaceChildren();
  if (data.errors) {
    preview.classList.add("stale");
    for (const e of data.errors) {
      const li = item("", e.line + ":" + e.col, e.message, e.snippet, e.suggestion);
      li.addEventListener("click", () => goTo(e.line, e.col));
      errors.appendChild(li);
    }
    const n = data.errors.length;
    statusEl.textContent = n + (n === 1 ? " error" : " errors");
    return;
  }
  preview.innerHTML = data.svg;
  preview.classList.remove("stale");
  for (const w of data.warnings || []) errors.appendChild(item("warning", "warning", w));
  statusEl.textContent = "ok";
}

editor.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(compile, 300);
});
editor.addEventListener("keydown", (e) => {
  if (e.key === "Tab") {
    e.preventDefault();
    editor.setRangeText("  ", editor.selectionStart, editor.selectionEnd, "end");
    editor.dispatchEvent(new Event("input"));
  }
});
compile();
</script>
</body>
</html>
"""


def render_page(example_json: str) -> str:
    """Return the page with ``example_json`` (a JSON string literal) embedded.

    ``</`` is escaped so the source cannot close the surrounding script tag.
    """
    return _PAGE.replace("__EXAMPLE__", example_json.replace("</", "<\\/"))

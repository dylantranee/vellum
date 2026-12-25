// Static code drawn like the editor (shared/editor.css, .code-sheet): the server
// renders each row's line number; this adds the indent guides inside blocks and
// the fold chevrons, from the same rules the editor uses (core/guides.ts).
import { blocks } from "../core/blocks.ts";
import { blockSpans, guideColumns, guideStyle, indentWidth } from "../core/guides.ts";
import { chevron } from "../shared/chevron.ts";
import { lexTokens } from "../shared/tokens.ts";

const TAB_SIZE = 2;

export function dressSheet(sheet: HTMLElement): void {
  const rows = [...sheet.querySelectorAll<HTMLElement>(":scope > .line")];
  const texts = rows.map((row) => row.querySelector<HTMLElement>(".text"));
  const lines = texts.map((text) => text?.textContent ?? "");
  const source = lines.join("\n");
  const { open = "", close = "" } = sheet.dataset;
  const spans = blockSpans(source, open && close ? blocks(lexTokens(source), open, close) : []);
  const indents = lines.map((line) => indentWidth(line, TAB_SIZE));
  const columns = guideColumns(indents, spans);
  const opens = new Set(spans.map(([first]) => first));
  rows.forEach((row, i) => {
    const text = texts[i];
    if (indents[i]) text?.style.setProperty("--indent", String(indents[i]));
    if (text && columns[i]?.length) {
      text.classList.add("cm-indent-guide");
      text.style.cssText += guideStyle(columns[i]);
    }
    if (opens.has(i)) row.querySelector(".fold")?.append(chevron(true));
  });
}

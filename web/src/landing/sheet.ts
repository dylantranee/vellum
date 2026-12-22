// Static code drawn like the editor (shared/editor.css, .code-sheet): the server
// renders each row's line number; this adds the indent guides inside blocks and
// the fold chevrons, from the same rules the editor uses (core/guides.ts).
import { blocks } from "../core/blocks.ts";
import { blockLines, guideCounts } from "../core/guides.ts";
import { chevron } from "../shared/chevron.ts";
import { lexTokens } from "../shared/tokens.ts";

const TAB_SIZE = 2;

export function dressSheet(sheet: HTMLElement): void {
  const rows = [...sheet.querySelectorAll<HTMLElement>(":scope > .line")];
  const texts = rows.map((row) => row.querySelector<HTMLElement>(".text"));
  const lines = texts.map((text) => text?.textContent ?? "");
  const source = lines.join("\n");
  const { open = "", close = "" } = sheet.dataset;
  const { inside, opens } = blockLines(source, open && close ? blocks(lexTokens(source), open, close) : []);
  const counts = guideCounts(lines, TAB_SIZE, inside);
  rows.forEach((row, i) => {
    const text = texts[i];
    if (text && counts[i]) {
      text.classList.add("cm-indent-guide");
      text.style.setProperty("--guides", String(counts[i]));
    }
    if (opens[i]) row.querySelector(".fold")?.append(chevron(true));
  });
}

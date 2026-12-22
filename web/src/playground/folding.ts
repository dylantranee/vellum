// The playground editor's structure aids: folding of `{ ... }` blocks with a drawn
// chevron in its own gutter, indent guides inside each block, the active line
// tint and CodeMirror's fold keymap. Blocks come from the lexer (core/blocks.ts),
// so braces in strings and comments never fold.
import { RangeSetBuilder, StateField, type EditorState, type Extension } from "@codemirror/state";
import {
  Decoration,
  EditorView,
  ViewPlugin,
  highlightActiveLine,
  highlightActiveLineGutter,
  keymap,
  type DecorationSet,
  type ViewUpdate,
} from "@codemirror/view";
import { codeFolding, foldGutter, foldKeymap, foldService } from "@codemirror/language";
import { blocks, type Block } from "../core/blocks.ts";
import { guideCounts } from "../core/guides.ts";
import { lexTokens } from "../shared/tokens.ts";
import type { LanguageReference } from "../shared/api.ts";

type Braces = Pick<LanguageReference["blocks"], "open" | "close">;

const SVG = "http://www.w3.org/2000/svg";

/** A thin stroked chevron pointing down; CSS turns it right when the block is folded. */
function chevron(open: boolean): HTMLElement {
  const marker = document.createElement("span");
  marker.className = `cm-fold-marker ${open ? "cm-fold-open" : "cm-fold-closed"}`;
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", "0 0 12 12");
  svg.setAttribute("width", "12");
  svg.setAttribute("height", "12");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(SVG, "path");
  path.setAttribute("d", "M3 4.5 6 7.5 9 4.5");
  path.setAttribute("fill", "none");
  path.setAttribute("stroke", "currentColor");
  path.setAttribute("stroke-width", "1.5");
  path.setAttribute("stroke-linecap", "round");
  path.setAttribute("stroke-linejoin", "round");
  svg.append(path);
  marker.append(svg);
  return marker;
}

/** Lines inside a block get an indent guide every two spaces of their indentation. */
function guides(state: EditorState, found: readonly Block[]): DecorationSet {
  const lines: string[] = [];
  for (let n = 1; n <= state.doc.lines; n += 1) lines.push(state.doc.line(n).text);
  const inside = lines.map(() => false);
  for (const { open, close } of found) {
    const last = state.doc.lineAt(close).number;
    for (let n = state.doc.lineAt(open).number + 1; n < last; n += 1) inside[n - 1] = true;
  }
  const counts = guideCounts(lines, state.tabSize, inside);
  const builder = new RangeSetBuilder<Decoration>();
  counts.forEach((count, i) => {
    if (count === 0) return;
    const line = state.doc.line(i + 1);
    builder.add(
      line.from,
      line.from,
      Decoration.line({ class: "cm-indent-guide", attributes: { style: `--guides: ${count}` } }),
    );
  });
  return builder.finish();
}

export function structure(braces: Braces): Extension {
  const blockField = StateField.define<Block[]>({
    create: (state) => blocks(lexTokens(state.doc.toString()), braces.open, braces.close),
    update: (value, tr) =>
      tr.docChanged ? blocks(lexTokens(tr.state.doc.toString()), braces.open, braces.close) : value,
  });

  const guidePlugin = ViewPlugin.fromClass(
    class {
      decorations: DecorationSet;
      constructor(view: EditorView) {
        this.decorations = guides(view.state, view.state.field(blockField));
      }
      update(update: ViewUpdate): void {
        if (update.docChanged) this.decorations = guides(update.state, update.state.field(blockField));
      }
    },
    { decorations: (plugin) => plugin.decorations },
  );

  return [
    blockField,
    // The block folds between its braces, so the folded line reads `{ ⋯ }`.
    foldService.of((state, lineStart, lineEnd) => {
      const block = state.field(blockField).find(
        (b) => b.open >= lineStart && b.open <= lineEnd && b.close > lineEnd,
      );
      return block ? { from: block.open + 1, to: block.close } : null;
    }),
    codeFolding({ placeholderText: "⋯" }),
    foldGutter({ markerDOM: chevron }),
    keymap.of(foldKeymap),
    guidePlugin,
    highlightActiveLine(),
    highlightActiveLineGutter(),
  ];
}

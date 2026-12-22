// The editor's structure aids: folding of `{ ... }` blocks with a drawn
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
import { blockLines, guideCounts } from "../core/guides.ts";
import { chevron } from "./chevron.ts";
import { lexTokens } from "./tokens.ts";
import type { LanguageReference } from "./api.ts";

type Braces = Pick<LanguageReference["blocks"], "open" | "close">;

/** Lines inside a block get an indent guide every two spaces of their indentation. */
function guides(state: EditorState, found: readonly Block[]): DecorationSet {
  const source = state.doc.toString();
  const counts = guideCounts(source.split("\n"), state.tabSize, blockLines(source, found).inside);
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

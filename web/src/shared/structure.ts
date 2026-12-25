// The editor's structure aids: folding of `{ ... }` blocks with a drawn
// chevron in its own gutter, indent guides inside each block, the active line
// tint, indentation as you type and CodeMirror's fold keymap. Blocks come from the lexer (core/blocks.ts),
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
import { blockSpans, guideColumns, guideStyle, indentWidth } from "../core/guides.ts";
import { chevron } from "./chevron.ts";
import { blockIndent, type Braces } from "./indent.ts";
import { lexTokens } from "./tokens.ts";

function guides(state: EditorState, found: readonly Block[]): DecorationSet {
  const source = state.doc.toString();
  const indents = source.split("\n").map((line) => indentWidth(line, state.tabSize));
  const columns = guideColumns(indents, blockSpans(source, found));
  const builder = new RangeSetBuilder<Decoration>();
  indents.forEach((indent, i) => {
    const at = columns[i]!;
    if (!indent && at.length === 0) return;
    const { from } = state.doc.line(i + 1);
    const style = [`--indent: ${indent ?? 0}`, ...(at.length ? [guideStyle(at)] : [])].join("; ");
    builder.add(from, from, Decoration.line({ class: at.length ? "cm-indent-guide" : "", attributes: { style } }));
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
    // A handled mousedown keeps the cursor in the code.
    foldGutter({ markerDOM: chevron, domEventHandlers: { mousedown: () => true } }),
    keymap.of(foldKeymap),
    guidePlugin,
    blockIndent(braces),
    highlightActiveLine(),
    highlightActiveLineGutter(),
  ];
}

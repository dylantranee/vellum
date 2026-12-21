// Completion, templates and the declaration tooltip in the playground editor. The
// pure rules live in core/completion.ts; this wires them into CodeMirror with the
// language reference from GET /language.
import { Prec, StateEffect, StateField, type EditorState, type Extension } from "@codemirror/state";
import {
  Decoration,
  EditorView,
  hoverTooltip,
  keymap,
  showTooltip,
  type Tooltip,
} from "@codemirror/view";
import {
  acceptCompletion,
  autocompletion,
  completionStatus,
  snippet,
  type CompletionContext,
  type CompletionResult,
} from "@codemirror/autocomplete";
import { completeAt, declarationAt, templateAt, type Declaration, type Vocabulary } from "../core/completion.ts";
import { lexTokens } from "../shared/tokens.ts";
import { tokenSpans } from "../shared/highlight.ts";

function complete(vocabulary: Vocabulary) {
  return (context: CompletionContext): CompletionResult | null => {
    const text = context.state.doc.toString();
    const found = completeAt(text, lexTokens(text), context.pos, vocabulary, context.explicit);
    if (!found) return null;
    const typed = context.pos - found.from;
    return {
      from: found.from,
      options: found.words.map((label) => ({ label })),
      // core/completion.ts already matched the prefix; the list shows it emphasised.
      filter: false,
      getMatch: () => (typed ? [0, typed] : []),
    };
  };
}

function expandTemplate(vocabulary: Vocabulary) {
  return (view: EditorView): boolean => {
    const { state } = view;
    const range = state.selection.main;
    if (!range.empty || state.selection.ranges.length > 1) return false;
    const text = state.doc.toString();
    const found = templateAt(text, lexTokens(text), range.head, vocabulary);
    if (!found) return false;
    snippet(found.template)(view, null, found.from, range.head);
    return true;
  };
}

/** `container backend "Backend"`, coloured as in the editor, then "line 15". */
function declarationDOM({ text, line }: Declaration, lineWord: string): HTMLElement {
  const dom = document.createElement("div");
  dom.className = "cm-declaration";
  const code = document.createElement("code");
  let at = 0;
  for (const [from, to, cls] of tokenSpans(text)) {
    if (from > at) code.append(text.slice(at, from));
    const span = document.createElement("span");
    span.className = cls;
    span.textContent = text.slice(from, to);
    code.append(span);
    at = to;
  }
  code.append(text.slice(at));
  const where = document.createElement("div");
  where.className = "cm-declaration-line";
  where.textContent = `${lineWord} ${line}`;
  dom.append(code, where);
  return dom;
}

const hoverMark = Decoration.mark({ class: "cm-hovered-id" });
const setHovered = StateEffect.define<{ from: number; to: number } | null>();
const hovered = StateField.define({
  create: () => Decoration.none,
  update(marks, tr) {
    for (const e of tr.effects) {
      if (e.is(setHovered)) marks = e.value ? Decoration.set(hoverMark.range(e.value.from, e.value.to)) : Decoration.none;
    }
    return tr.docChanged ? Decoration.none : marks;
  },
  provide: (field) => EditorView.decorations.from(field),
});

/** The declaration tooltip for the id at `pos`, anchored to that id. */
function declarationTooltip(state: EditorState, pos: number, vocabulary: Vocabulary, lineWord: string, onShow?: (from: number, to: number) => void, onHide?: () => void): Tooltip | null {
  const text = state.doc.toString();
  const found = declarationAt(text, lexTokens(text), pos, vocabulary);
  const word = state.wordAt(pos);
  if (!found || !word) return null;
  return {
    pos: word.from,
    end: word.to,
    above: false,
    create: () => ({
      dom: declarationDOM(found, lineWord),
      mount: () => onShow?.(word.from, word.to),
      destroy: () => onHide?.(),
    }),
  };
}

// Keyboard: Ctrl+K Ctrl+I (Cmd on a Mac) shows the tooltip for the id at the cursor,
// as in VS Code; moving the cursor, editing or Esc closes it.
const toggleKeyTip = StateEffect.define<Tooltip | null>();
const keyTip = StateField.define<Tooltip | null>({
  create: () => null,
  update(tip, tr) {
    for (const e of tr.effects) if (e.is(toggleKeyTip)) return e.value;
    return tr.docChanged || tr.selection ? null : tip;
  },
  provide: (field) => showTooltip.from(field),
});

export interface AssistOptions {
  /** "line" in the tooltip's "line 15". */
  lineWord: string;
}

export function assist(vocabulary: Vocabulary, { lineWord }: AssistOptions): Extension {
  return [
    autocompletion({
      override: [complete(vocabulary)],
      icons: false,
      tooltipClass: () => "cm-words",
    }),
    hovered,
    keyTip,
    // Never over an open completion list, and not on touch, where a tap would leave one behind.
    hoverTooltip(
      (view, pos) =>
        completionStatus(view.state) !== null || !matchMedia("(hover: hover)").matches
          ? null
          : declarationTooltip(
              view.state,
              pos,
              vocabulary,
              lineWord,
              (from, to) => queueMicrotask(() => view.dispatch({ effects: setHovered.of({ from, to }) })),
              () => queueMicrotask(() => view.dispatch({ effects: setHovered.of(null) })),
            ),
      { hideOnChange: true },
    ),
    // Tab: a template after an element keyword, else accept the open completion,
    // else the editor's own indentation (indentWithTab) runs.
    Prec.high(
      keymap.of([
        {
          key: "Tab",
          run: (view) => expandTemplate(vocabulary)(view) || acceptCompletion(view),
        },
        {
          key: "Mod-k Mod-i",
          run: (view) => {
            const tip = declarationTooltip(view.state, view.state.selection.main.head, vocabulary, lineWord);
            view.dispatch({ effects: toggleKeyTip.of(tip) });
            return true;
          },
        },
        {
          key: "Escape",
          run: (view) => {
            if (!view.state.field(keyTip)) return false;
            view.dispatch({ effects: toggleKeyTip.of(null) });
            return true;
          },
        },
      ]),
    ),
  ];
}

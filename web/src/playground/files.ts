// The source as a file: autosave to localStorage, Open and Save of .c4 files,
// and Reset to example. Open and Reset replace the document and the file name
// in one CodeMirror transaction, so Ctrl-Z brings back both.
import { StateEffect, StateField, Transaction } from "@codemirror/state";
import { EditorView } from "@codemirror/view";
import { invertedEffects } from "@codemirror/commands";
import { fetchJson, type ExampleResponse } from "../shared/api.ts";
import { download } from "../shared/download.ts";

const SOURCE_KEY = "vellum.source";
const NAME_KEY = "vellum.name";
const EXTENSION = ".c4";

export interface FilesOptions {
  view: EditorView;
  input: HTMLInputElement;
  exampleName: string;
  onName: (name: string) => void;
  onReplaced: () => void;
}

export interface Files {
  readonly name: string;
  /** Save the source on every change, so closing the tab loses nothing. */
  autosave(text: string): void;
  /** Restore the autosaved source, or load the example on a first visit. */
  restore(): Promise<void>;
  open(): void;
  save(): void;
  resetToExample(): Promise<void>;
  /** Load a landing example by stem ("shop") under its file name, as one undoable change. */
  loadExample(stem: string): Promise<void>;
  /** Replace the source and its name as one undoable change, as Open does. */
  replace(text: string, name: string): void;
  /** Rename the file without touching the source; undo leaves the name alone. */
  rename(name: string): void;
}

export function createFiles({ view, input, exampleName, onName, onReplaced }: FilesOptions): Files {
  let example: string | null = null;

  // The name lives in the editor state, and undo inverts its changes like edits.
  const setName = StateEffect.define<string>();
  const nameField = StateField.define<string>({
    create: () => exampleName,
    update: (value, tr) => tr.effects.reduce((v, e) => (e.is(setName) ? e.value : v), value),
  });
  view.dispatch({
    effects: StateEffect.appendConfig.of([
      nameField,
      invertedEffects.of((tr) =>
        tr.effects.some((e) => e.is(setName)) ? [setName.of(tr.startState.field(nameField))] : [],
      ),
      EditorView.updateListener.of((update) => {
        const before = update.startState.field(nameField, false);
        const name = update.state.field(nameField);
        // Adding the field is not a rename: it must not overwrite the saved name.
        if (before !== undefined && name !== before) {
          localStorage.setItem(NAME_KEY, name);
          onName(name);
        }
      }),
    ]),
  });

  function replaceFile(text: string, name: string): void {
    view.dispatch({
      changes: { from: 0, to: view.state.doc.length, insert: text },
      effects: setName.of(name),
    });
  }

  async function exampleSource(): Promise<string> {
    if (example === null) {
      example = (await fetchJson<ExampleResponse>("/example")).source;
    }
    return example;
  }

  input.addEventListener("change", async () => {
    const file = input.files?.[0];
    input.value = "";
    if (!file) return;
    replaceFile(await file.text(), file.name);
    onReplaced();
  });

  return {
    get name() {
      return view.state.field(nameField);
    },

    autosave(text) {
      localStorage.setItem(SOURCE_KEY, text);
    },

    async restore() {
      const saved = localStorage.getItem(SOURCE_KEY);
      const text = saved ?? (await exampleSource().catch(() => ""));
      const name = saved === null ? exampleName : (localStorage.getItem(NAME_KEY) ?? exampleName);
      // The initial text is not an edit: keep it out of the undo history.
      view.dispatch({
        changes: { from: 0, to: view.state.doc.length, insert: text },
        effects: setName.of(name),
        annotations: Transaction.addToHistory.of(false),
      });
      localStorage.setItem(NAME_KEY, name);
      onName(name);
    },

    open() {
      input.click();
    },

    save() {
      const name = view.state.field(nameField);
      const filename = name.endsWith(EXTENSION) ? name : `${name}${EXTENSION}`;
      download(new Blob([view.state.doc.toString()], { type: "text/plain;charset=utf-8" }), filename);
    },

    async resetToExample() {
      replaceFile(await exampleSource(), exampleName);
      onReplaced();
    },

    async loadExample(stem) {
      const { source } = await fetchJson<ExampleResponse>(`/example?name=${encodeURIComponent(stem)}`);
      replaceFile(source, `${stem}${EXTENSION}`);
      onReplaced();
    },

    replace(text, name) {
      replaceFile(text, name);
      onReplaced();
    },

    rename(name) {
      view.dispatch({ effects: setName.of(name), annotations: Transaction.addToHistory.of(false) });
    },
  };
}

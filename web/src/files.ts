// The source as a file: autosave to localStorage, Open and Save of .c4 files,
// and Reset to example. Open and Reset replace the document in one CodeMirror
// transaction, so Ctrl-Z brings back what was there before.
import { Transaction } from "@codemirror/state";
import type { EditorView } from "@codemirror/view";
import { fetchJson, type ExampleResponse } from "./api";
import { replaceSource } from "./editor";
import { download } from "./download";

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
}

export function createFiles({ view, input, exampleName, onName, onReplaced }: FilesOptions): Files {
  let name = exampleName;
  let example: string | null = null;

  function setName(next: string): void {
    name = next;
    localStorage.setItem(NAME_KEY, name);
    onName(name);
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
    replaceSource(view, await file.text());
    setName(file.name);
    onReplaced();
  });

  return {
    get name() {
      return name;
    },

    autosave(text) {
      localStorage.setItem(SOURCE_KEY, text);
    },

    async restore() {
      const saved = localStorage.getItem(SOURCE_KEY);
      const text = saved ?? (await exampleSource().catch(() => ""));
      setName(saved === null ? exampleName : (localStorage.getItem(NAME_KEY) ?? exampleName));
      // The initial text is not an edit: keep it out of the undo history.
      view.dispatch({
        changes: { from: 0, to: view.state.doc.length, insert: text },
        annotations: Transaction.addToHistory.of(false),
      });
    },

    open() {
      input.click();
    },

    save() {
      const filename = name.endsWith(EXTENSION) ? name : `${name}${EXTENSION}`;
      download(new Blob([view.state.doc.toString()], { type: "text/plain;charset=utf-8" }), filename);
    },

    async resetToExample() {
      replaceSource(view, await exampleSource());
      setName(exampleName);
      onReplaced();
    },
  };
}

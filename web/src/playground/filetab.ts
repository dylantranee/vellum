// The file tab on top of the editor card. The name is a button; clicking it
// swaps in a text field for the stem alone, with ".c4" fixed after it. Enter or
// leaving the field renames, Esc cancels, and an empty or invalid stem reverts.
import { fileStem, renamed } from "../core/filename.ts";
import { required } from "../shared/dom.ts";

export interface FileTab {
  show(name: string): void;
}

export function createFileTab(tab: HTMLElement, onRename: (name: string) => void): FileTab {
  const button = required<HTMLButtonElement>(tab, ".file-name");
  const stem = required(button, ".file-stem");
  const editor = required(tab, ".file-rename");
  const input = required<HTMLInputElement>(editor, "input");
  let name = "";

  // The field is as wide as its text, so ".c4" follows the stem as it does at rest.
  const fit = (): void => {
    input.style.width = `${Math.max(input.value.length, 1) + 1}ch`;
  };

  function edit(): void {
    input.value = fileStem(name);
    fit();
    button.hidden = true;
    editor.hidden = false;
    input.focus();
    input.select();
  }

  function finish(commit: boolean, refocus: boolean): void {
    if (editor.hidden) return;
    const next = commit ? renamed(name, input.value) : name;
    editor.hidden = true;
    button.hidden = false;
    if (refocus) button.focus();
    if (next !== name) onRename(next);
  }

  button.addEventListener("click", edit);
  input.addEventListener("input", fit);
  input.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    if (event.key === "Enter" || event.key === "Escape") {
      event.preventDefault();
      // Esc here only cancels the rename; panels further up must not close.
      event.stopPropagation();
      finish(event.key === "Enter", true);
    }
  });
  input.addEventListener("blur", () => finish(true, false));

  return {
    show(next) {
      name = next;
      stem.textContent = fileStem(next);
    },
  };
}

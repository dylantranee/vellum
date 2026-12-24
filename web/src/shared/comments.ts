// The comment syntax of .c4, which CodeMirror's Mod-/ (toggleComment) reads.
import { EditorState, type Extension } from "@codemirror/state";

export const lineComments: Extension = EditorState.languageData.of(() => [{ commentTokens: { line: "//" } }]);

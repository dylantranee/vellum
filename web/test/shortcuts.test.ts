// The playground's shortcut table, exactly as docs/design.md ("Keyboard
// shortcuts") gives it. Key presses are written as a browser reports them on a US
// layout unless the test says otherwise.
import { test } from "node:test";
import assert from "node:assert/strict";
import { platformOf, shortcutFor, type KeyPress } from "../src/core/shortcuts.ts";

const press = (code: string, key: string, more: Partial<KeyPress> = {}): KeyPress => ({
  code,
  key,
  ctrl: false,
  meta: false,
  shift: false,
  alt: false,
  focus: "elsewhere",
  platform: "other",
  ...more,
});
const action = (p: KeyPress): string | null => shortcutFor(p)?.action ?? null;
const ctrl = { ctrl: true } as const;
const cmd = { meta: true, platform: "mac" } as const;
const drawing = { focus: "drawing" } as const;

test("Ctrl+O opens and Ctrl+S saves, wherever focus is", () => {
  for (const focus of ["elsewhere", "drawing"] as const) {
    assert.equal(action(press("KeyO", "o", { ...ctrl, focus })), "open");
    assert.equal(action(press("KeyS", "s", { ...ctrl, focus })), "save");
  }
});

test("Mac uses Cmd where the table says Ctrl", () => {
  assert.equal(action(press("KeyO", "o", cmd)), "open");
  assert.equal(action(press("KeyS", "s", cmd)), "save");
  // Ctrl on a Mac, and the Windows key elsewhere, are not the shortcut's modifier.
  assert.equal(action(press("KeyS", "s", { ctrl: true, platform: "mac" })), null);
  assert.equal(action(press("KeyS", "s", { meta: true })), null);
});

test("Ctrl+Shift+E opens the Download menu; Ctrl+E does not", { todo: "red" }, () => {
  assert.equal(action(press("KeyE", "E", { ...ctrl, shift: true })), "download");
  assert.equal(action(press("KeyE", "E", { ...cmd, shift: true })), "download");
  assert.equal(action(press("KeyE", "e", ctrl)), null);
});

test("Shift+Alt+C copies the PNG, even though a Mac reports the key as Ç", () => {
  assert.equal(action(press("KeyC", "C", { shift: true, alt: true })), "copy-png");
  assert.equal(action(press("KeyC", "Ç", { shift: true, alt: true, platform: "mac" })), "copy-png");
  assert.equal(action(press("KeyC", "C", { shift: true, alt: true, ...drawing })), "copy-png");
  // Ctrl+Alt is AltGr on Windows: not the shortcut.
  assert.equal(action(press("KeyC", "C", { shift: true, alt: true, ctrl: true })), null);
});

test("= and - zoom, with or without Ctrl, only while the drawing has focus", () => {
  assert.equal(action(press("Equal", "=", drawing)), "zoom-in");
  assert.equal(action(press("Minus", "-", drawing)), "zoom-out");
  assert.equal(action(press("Equal", "=", { ...drawing, ...ctrl })), "zoom-in");
  assert.equal(action(press("Minus", "-", { ...drawing, ...ctrl })), "zoom-out");
  assert.equal(action(press("Equal", "=", { ...drawing, ...cmd })), "zoom-in");
  assert.equal(action(press("Equal", "=")), null);
  assert.equal(action(press("Minus", "-", ctrl)), null);
});

test("Shift+0 is 100 % and Shift+1 is Fit, by the key, not the character", () => {
  assert.equal(action(press("Digit0", ")", { ...drawing, shift: true })), "zoom-actual");
  assert.equal(action(press("Digit1", "!", { ...drawing, shift: true })), "fit");
  assert.equal(action(press("Digit0", "0", drawing)), null);
  assert.equal(action(press("Digit1", "1", drawing)), null);
  assert.equal(action(press("Digit1", "!", { shift: true })), null);
});

test("arrow keys pan the drawing, further with Shift", () => {
  assert.deepEqual(shortcutFor(press("ArrowLeft", "ArrowLeft", drawing)), { action: "pan", x: -1, y: 0, far: false });
  assert.deepEqual(shortcutFor(press("ArrowRight", "ArrowRight", drawing)), { action: "pan", x: 1, y: 0, far: false });
  assert.deepEqual(shortcutFor(press("ArrowUp", "ArrowUp", drawing)), { action: "pan", x: 0, y: -1, far: false });
  assert.deepEqual(
    shortcutFor(press("ArrowDown", "ArrowDown", { ...drawing, shift: true })),
    { action: "pan", x: 0, y: 1, far: true },
  );
  assert.equal(shortcutFor(press("ArrowLeft", "ArrowLeft")), null);
});

test("? opens Syntax with the drawing focused; Ctrl+Shift+/ anywhere", () => {
  assert.equal(action(press("Slash", "?", { ...drawing, shift: true })), "syntax");
  assert.equal(action(press("Slash", "?", { shift: true })), null);
  assert.equal(action(press("Slash", "?", { ...ctrl, shift: true })), "syntax");
  assert.equal(action(press("Slash", "?", { ...cmd, shift: true })), "syntax");
  // On a German layout ? is Shift+ß, the key US calls Minus: it is still "?", not zoom out.
  assert.equal(action(press("Minus", "?", { ...drawing, shift: true })), "syntax");
});

test("the editor's own Ctrl+/ and Ctrl+Shift+K are left alone", () => {
  assert.equal(shortcutFor(press("Slash", "/", ctrl)), null);
  assert.equal(shortcutFor(press("KeyK", "K", { ...ctrl, shift: true })), null);
});

test("plain typing is never a shortcut", () => {
  for (const [code, key] of [["KeyO", "o"], ["KeyS", "s"], ["Equal", "="], ["Digit0", "0"], ["Escape", "Escape"]]) {
    assert.equal(shortcutFor(press(code!, key!)), null, key);
  }
});

test("Macs, iPhones and iPads use Cmd", () => {
  for (const name of ["MacIntel", "macOS", "iPhone", "iPad"]) assert.equal(platformOf(name), "mac", name);
  for (const name of ["Win32", "Windows", "Linux x86_64", "Android", ""]) assert.equal(platformOf(name), "other", name);
});

test("the editor's fold keys are left to the editor", () => {
  for (const code of ["BracketLeft", "BracketRight"]) {
    assert.equal(action(press(code, code === "BracketLeft" ? "{" : "}", { ...ctrl, shift: true })), null);
    assert.equal(action(press(code, code === "BracketLeft" ? "[" : "]", { ...ctrl, alt: true })), null);
    assert.equal(action(press(code, "“", { ...cmd, alt: true })), null);
  }
});

test("Ctrl+K Ctrl+I, the declaration tooltip, is left to the editor", () => {
  assert.equal(action(press("KeyK", "k", ctrl)), null);
  assert.equal(action(press("KeyI", "i", ctrl)), null);
});

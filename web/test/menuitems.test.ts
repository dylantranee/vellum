// Copy PNG, Copy SVG and Share read "Copied" in their menu, so choosing them
// leaves the menu open; the downloads, file actions and links close it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { keepsMenuOpen } from "../src/core/menuitems.ts";

test("the copies keep their menu open", { todo: "red" }, () => {
  for (const action of ["copy-png", "copy-svg", "share"]) assert.equal(keepsMenuOpen(action), true, action);
});

test("every other item closes its menu", () => {
  for (const action of ["download-svg", "download-png", "open", "save", "reset", ""]) {
    assert.equal(keepsMenuOpen(action), false, action);
  }
});

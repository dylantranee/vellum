// Folding and the indent guide: the `{ ... }` blocks of the source, found from
// the lexer's tokens so braces inside strings and comments do not count.
import { test } from "node:test";
import assert from "node:assert/strict";
import { blocks } from "../src/core/blocks.ts";
import { lexTokens } from "../src/shared/tokens.ts";

const SOURCE = [
  'system s "S" {',
  '  container a "A {not a block}" // nor { this',
  "}",
  'person p "P"',
].join("\n");

test("a system block runs from its opening brace to its closing one", { todo: "red" }, () => {
  const open = SOURCE.indexOf("{");
  const close = SOURCE.lastIndexOf("}");
  assert.deepEqual(blocks(lexTokens(SOURCE), "{", "}"), [{ open, close }]);
});

test("an unclosed block is not a block", { todo: "red" }, () => {
  assert.deepEqual(blocks(lexTokens('system s "S" {\n  container a "A"'), "{", "}"), []);
});

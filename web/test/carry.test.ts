// "Open the playground" on the landing page carries the hero editor's edited text
// (or an example's source) into the playground through the share link.
import { test } from "node:test";
import assert from "node:assert/strict";
import { playgroundHref } from "../src/landing/carry.ts";
import { sourceFromHash } from "../src/core/share.ts";

test("the playground link carries the source in its share fragment", { todo: "red" }, async () => {
  const source = 'person reader "Reader"\nsystem shop "Shop" {\n  container web "Web" right-of reader\n}\n';
  const href = await playgroundHref(source);

  assert.ok(href.startsWith("/playground#s="), href);
  assert.equal(await sourceFromHash(href.slice("/playground".length)), source);
});

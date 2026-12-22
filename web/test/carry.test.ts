// "Open the playground" on the landing page carries the hero editor's edited text
// (or an example's source) into the playground through the share link.
import { test } from "node:test";
import assert from "node:assert/strict";
import { playgroundHref } from "../src/landing/carry.ts";
import { sourceFromHash, viewFromHash } from "../src/core/share.ts";

test("the playground link carries the source in its share fragment", async () => {
  const source = 'person reader "Reader"\nsystem shop "Shop" {\n  container web "Web" right-of reader\n}\n';
  const href = await playgroundHref(source);

  assert.ok(href.startsWith("/playground#s="), href);
  assert.equal(await sourceFromHash(href.slice("/playground".length)), source);
});

test("the playground link opens on the drawing it names", async () => {
  const hash = async (view?: string): Promise<string> => (await playgroundHref("", view)).slice("/playground".length);

  assert.equal(viewFromHash(await hash("containers-mangahub")), "containers-mangahub");
  assert.equal(viewFromHash(await hash()), null);
});

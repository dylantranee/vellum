// The share link (docs/design.md, "Playground"): /playground#s=<base64url of the
// deflate-raw of the UTF-8 source>. Tested by round trips and by inputs worked out
// by hand, never by a fixture the code produced.
import { test } from "node:test";
import assert from "node:assert/strict";
import { shareHash, sourceFromHash, viewFromHash } from "../src/core/share.ts";

const MANGAHUB = `person reader "Reader" desc="Tracks manga and chats."

system mangahub "MangaHub" {
  container tui "TUI client" tech="Go, tview" shape=browser
      right-of reader gap=230
  container backend "Backend" tech="Go, Gin" shape=terminal
      right-of tui gap=190
}

reader -> tui "Uses"
tui -> backend "Calls the API"
`;

test("a source comes back from its own link unchanged", async () => {
  for (const source of [MANGAHUB, "", "person a \"A\"\n", MANGAHUB.repeat(40)]) {
    assert.equal(await sourceFromHash(await shareHash(source)), source);
  }
});

test("unicode survives the round trip", async () => {
  const source = 'person yuki "雪 Yuki" desc="Lit les mangas – ✓ 📚"\n';
  assert.equal(await sourceFromHash(await shareHash(source)), source);
});

test("the fragment is #s= and URL-safe base64 without padding", async () => {
  const hash = await shareHash(MANGAHUB.repeat(3) + "é~?/+");
  assert.match(hash, /^#s=[A-Za-z0-9_-]+$/);
});

test("the link is shorter than the source it carries", async () => {
  assert.ok((await shareHash(MANGAHUB)).length < MANGAHUB.length);
});

test("a hand-made stored deflate block decodes", async () => {
  // Stored block, final: 01, LEN 2 = 02 00, NLEN = FD FF, then "hi" = 68 69.
  // base64url of 01 02 00 FD FF 68 69 is AQIA_f9oaQ.
  assert.equal(await sourceFromHash("#s=AQIA_f9oaQ"), "hi");
});

test("a fragment without a source is null", async () => {
  for (const hash of ["", "#", "#s=", "#x=AQIA_f9oaQ", "#section-2"]) {
    assert.equal(await sourceFromHash(hash), null, hash);
  }
});

test("a malformed fragment is null, not an error", async () => {
  const malformed = [
    "#s=!!!!", // not base64url
    "#s=aGVsbG8", // base64 of "hello", which is not deflate data
    "#s=AQIA_f9o", // the stored block above, cut short
    "#s=AQIA_f9oaQ==", // standard padding is not part of the format
    "#s=AQIA_f9o_w", // stored block whose byte FF is not UTF-8
  ];
  for (const hash of malformed) {
    assert.equal(await sourceFromHash(hash), null, hash);
  }
});

test("the open drawing travels as &v= after the source", async () => {
  const hash = await shareHash(MANGAHUB, "context-mangahub");
  assert.match(hash, /^#s=[A-Za-z0-9_-]+&v=context-mangahub$/);
  assert.equal(await sourceFromHash(hash), MANGAHUB);
  assert.equal(viewFromHash(hash), "context-mangahub");
});

test("an old link names no drawing", () => {
  assert.equal(viewFromHash("#s=AQIA_f9oaQ"), null);
  assert.equal(viewFromHash("#s=AQIA_f9oaQ&v="), null);
});

// The share link (docs/design.md, "Playground"): /playground#s=<base64url of the
// deflate-raw of the UTF-8 source>. Tested by round trips and by inputs worked out
// by hand, never by a fixture the code produced.
import { test } from "node:test";
import assert from "node:assert/strict";
import { shareHash, sourceFromHash } from "../src/core/share.ts";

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

test("a source comes back from its own link unchanged", { todo: "red" }, async () => {
  for (const source of [MANGAHUB, "", "person a \"A\"\n", MANGAHUB.repeat(40)]) {
    assert.equal(await sourceFromHash(await shareHash(source)), source);
  }
});

test("unicode survives the round trip", { todo: "red" }, async () => {
  const source = 'person yuki "雪 Yuki" desc="Lit les mangas – ✓ 📚"\n';
  assert.equal(await sourceFromHash(await shareHash(source)), source);
});

test("the fragment is #s= and URL-safe base64 without padding", { todo: "red" }, async () => {
  const hash = await shareHash(MANGAHUB.repeat(3) + "é~?/+");
  assert.match(hash, /^#s=[A-Za-z0-9_-]+$/);
});

test("the link is shorter than the source it carries", { todo: "red" }, async () => {
  assert.ok((await shareHash(MANGAHUB)).length < MANGAHUB.length);
});

test("a hand-made stored deflate block decodes", { todo: "red" }, async () => {
  // Stored block, final: 01, LEN 2 = 02 00, NLEN = FD FF, then "hi" = 68 69.
  // base64url of 01 02 00 FD FF 68 69 is AQIA_f9oaQ.
  assert.equal(await sourceFromHash("#s=AQIA_f9oaQ"), "hi");
});

test("a fragment without a source is null", { todo: "red" }, async () => {
  for (const hash of ["", "#", "#s=", "#x=AQIA_f9oaQ", "#section-2"]) {
    assert.equal(await sourceFromHash(hash), null, hash);
  }
});

test("a malformed fragment is null, not an error", { todo: "red" }, async () => {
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

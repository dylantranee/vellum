// The build's manifest: each entry's logical name ("landing/main.js") mapped to
// the content-hashed file esbuild wrote, relative to the output folder.
import { test } from "node:test";
import assert from "node:assert/strict";
import { manifest } from "../scripts/manifest.ts";

const OUT = "../vellum/adapters/web/static/dist";

const METAFILE = {
  outputs: {
    [`${OUT}/landing/main-AAAA1111.js`]: {
      entryPoint: "src/landing/main.ts",
      cssBundle: `${OUT}/landing/main-BBBB2222.css`,
    },
    [`${OUT}/landing/main-BBBB2222.css`]: {},
    [`${OUT}/docs/main-CCCC3333.js`]: { entryPoint: "src/docs/main.ts" },
    [`${OUT}/chunks/chunk-DDDD4444.js`]: {},
    [`${OUT}/assets/onest-EEEE5555.woff2`]: {},
  },
};

test("each entry's script and stylesheet map to their hashed files", () => {
  assert.deepEqual(manifest(METAFILE, OUT, "src"), {
    "landing/main.js": "landing/main-AAAA1111.js",
    "landing/main.css": "landing/main-BBBB2222.css",
    "docs/main.js": "docs/main-CCCC3333.js",
  });
});

test("chunks and fonts are left out, since only bundles link them", () => {
  const names = Object.keys(manifest(METAFILE, OUT, "src"));

  assert.ok(names.every((name) => !name.startsWith("chunks/") && !name.startsWith("assets/")));
});

// Bundles the landing, playground and docs entries into the web adapter's
// static/dist/ with content-hashed names, and writes dist/manifest.json.
import { rmSync, writeFileSync } from "node:fs";
import { build } from "esbuild";
import { manifest } from "./manifest.ts";

const OUTDIR = "../vellum/adapters/web/static/dist";
const OUTBASE = "src";
const ENTRY_POINTS = ["src/playground/main.ts", "src/landing/main.ts", "src/docs/main.ts"];

rmSync(OUTDIR, { recursive: true, force: true });

const result = await build({
  entryPoints: ENTRY_POINTS,
  bundle: true,
  splitting: true,
  minify: true,
  format: "esm",
  target: "es2022",
  outbase: OUTBASE,
  outdir: OUTDIR,
  entryNames: "[dir]/[name]-[hash]",
  chunkNames: "chunks/[name]-[hash]",
  assetNames: "assets/[name]-[hash]",
  loader: { ".woff2": "file", ".woff": "file" },
  metafile: true,
  logLevel: "info",
});

writeFileSync(`${OUTDIR}/manifest.json`, `${JSON.stringify(manifest(result.metafile, ENTRY_POINTS, OUTDIR, OUTBASE), null, 2)}\n`);

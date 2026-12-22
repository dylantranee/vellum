// Turns esbuild's metafile into the manifest the server reads: each entry's
// logical name ("landing/main.js", "landing/main.css") mapped to its hashed file.
// Modules the bundles import lazily have entry points too; they are left out.

export interface Metafile {
  outputs: Record<string, { entryPoint?: string; cssBundle?: string }>;
}

function relative(path: string, folder: string): string {
  const prefix = folder.endsWith("/") ? folder : `${folder}/`;
  if (!path.startsWith(prefix)) throw new Error(`${path} is outside ${folder}`);
  return path.slice(prefix.length);
}

export function manifest(
  metafile: Metafile,
  entryPoints: readonly string[],
  outdir: string,
  outbase: string,
): Record<string, string> {
  const names: Record<string, string> = {};
  for (const [output, { entryPoint, cssBundle }] of Object.entries(metafile.outputs)) {
    if (!entryPoint || !entryPoints.includes(entryPoint)) continue;
    const logical = relative(entryPoint, outbase).replace(/\.ts$/, "");
    names[`${logical}.js`] = relative(output, outdir);
    if (cssBundle) names[`${logical}.css`] = relative(cssBundle, outdir);
  }
  return names;
}

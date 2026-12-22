export interface Metafile {
  outputs: Record<string, { entryPoint?: string; cssBundle?: string }>;
}

export function manifest(_metafile: Metafile, _outdir: string, _outbase: string): Record<string, string> {
  throw new Error("not built yet");
}

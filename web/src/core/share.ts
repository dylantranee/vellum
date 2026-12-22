// Pure: the share link's fragment (docs/design.md, "Playground": a shareable link
// with the source compressed into it, no server storage). The source is UTF-8,
// compressed with deflate-raw and written as base64url without padding:
// /playground#s=<payload>, then &v=<key> for the open drawing of a file with several.
// Uses only CompressionStream, TextEncoder and btoa,
// which the browser and Node both have, so node --test runs it directly.

const PARAM = "s";
const VIEW_PARAM = "v";
const BASE64URL = /^[A-Za-z0-9_-]+$/;

async function through(bytes: Uint8Array<ArrayBuffer>, stream: CompressionStream | DecompressionStream): Promise<Uint8Array> {
  const out = new Response(new Blob([bytes]).stream().pipeThrough(stream));
  return new Uint8Array(await out.arrayBuffer());
}

function toBase64url(bytes: Uint8Array): string {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromBase64url(text: string): Uint8Array<ArrayBuffer> {
  const binary = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(binary, (c) => c.charCodeAt(0));
}

/** The fragment that carries `source`, "#s=" and its payload, and the key of the open drawing. */
export async function shareHash(source: string, view: string | null = null): Promise<string> {
  const packed = await through(new TextEncoder().encode(source), new CompressionStream("deflate-raw"));
  return `#${PARAM}=${toBase64url(packed)}${view ? `&${VIEW_PARAM}=${encodeURIComponent(view)}` : ""}`;
}

/** The key of the drawing a location.hash opens, or null when it names none. */
export function viewFromHash(hash: string): string | null {
  return new URLSearchParams(hash.replace(/^#/, "")).get(VIEW_PARAM) || null;
}

/** The source a location.hash carries, or null when it has none or it is malformed. */
export async function sourceFromHash(hash: string): Promise<string | null> {
  const payload = new URLSearchParams(hash.replace(/^#/, "")).get(PARAM);
  if (!payload || !BASE64URL.test(payload)) return null;
  try {
    const bytes = await through(fromBase64url(payload), new DecompressionStream("deflate-raw"));
    return new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  } catch {
    return null;
  }
}

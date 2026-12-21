// Pure: the share link's fragment (docs/design.md, "Playground": a shareable link
// with the source compressed into it, no server storage). The source is UTF-8,
// compressed with deflate-raw and written as base64url without padding:
// /playground#s=<payload>. Uses only CompressionStream, TextEncoder and btoa,
// which the browser and Node both have, so node --test runs it directly.

/** The fragment that carries `source`, "#s=" and its payload. */
export async function shareHash(_source: string): Promise<string> {
  return "";
}

/** The source a location.hash carries, or null when it has none or it is malformed. */
export async function sourceFromHash(_hash: string): Promise<string | null> {
  return null;
}

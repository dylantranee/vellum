// Export the last good drawing: the SVG as it came from the server, or a PNG
// rasterised from it at twice its size, as a download or on the clipboard.
//
// The clipboard writes build their ClipboardItem synchronously, inside the click
// (or key) handler, with a Promise<Blob> for anything still being made: Safari
// drops the gesture's permission across an await (docs/design.md, "Playground").
import { download } from "../shared/download.ts";

const PNG_SCALE = 2;

function svgBlob(markup: string): Blob {
  return new Blob([markup], { type: "image/svg+xml;charset=utf-8" });
}

async function pngBlob(markup: string): Promise<Blob> {
  const url = URL.createObjectURL(svgBlob(markup));
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil(image.naturalWidth * PNG_SCALE);
    canvas.height = Math.ceil(image.naturalHeight * PNG_SCALE);
    const context = canvas.getContext("2d");
    if (!context) throw new Error("no 2d canvas");
    context.scale(PNG_SCALE, PNG_SCALE);
    context.drawImage(image, 0, 0);
    const png = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
    if (!png) throw new Error("PNG encoding failed");
    return png;
  } finally {
    URL.revokeObjectURL(url);
  }
}

export function downloadSvg(markup: string, base: string): void {
  download(svgBlob(markup), `${base}.svg`);
}

export async function downloadPng(markup: string, base: string): Promise<void> {
  download(await pngBlob(markup), `${base}.png`);
}

/**
 * What this page can put on the clipboard. Plain HTTP on a LAN address (the
 * Docker image opened from another machine) is not a secure context, so there
 * is no navigator.clipboard and no ClipboardItem at all.
 */
export const canCopyText = (): boolean => typeof navigator.clipboard !== "undefined";
export const canCopyImage = (): boolean => canCopyText() && typeof ClipboardItem !== "undefined";

const textBlob = (text: string): Blob => new Blob([text], { type: "text/plain" });

/** Copy text that may still be being made (the share link is compressed first). */
export function copyText(text: Promise<string>): Promise<void> {
  if (typeof ClipboardItem === "undefined") return text.then((t) => navigator.clipboard.writeText(t));
  return navigator.clipboard.write([new ClipboardItem({ "text/plain": text.then(textBlob) })]);
}

export function copyPng(markup: string): Promise<void> {
  return navigator.clipboard.write([new ClipboardItem({ "image/png": pngBlob(markup) })]);
}

/**
 * Copy the SVG markup as text, plus image/svg+xml where the browser can put it on
 * the clipboard (Chrome only today); office apps may still paste it as text.
 */
export function copySvg(markup: string): Promise<void> {
  if (typeof ClipboardItem === "undefined") return navigator.clipboard.writeText(markup);
  const types: Record<string, Blob> = { "text/plain": textBlob(markup) };
  const item = ClipboardItem as unknown as { supports?: (type: string) => boolean };
  if (item.supports?.("image/svg+xml")) types["image/svg+xml"] = new Blob([markup], { type: "image/svg+xml" });
  return navigator.clipboard.write([new ClipboardItem(types)]);
}

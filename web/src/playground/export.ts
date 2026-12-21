// Export the last good drawing: the SVG as it came from the server, or a PNG
// rasterised from it at twice its size.
import { download } from "../shared/download.ts";

const PNG_SCALE = 2;

function svgBlob(markup: string): Blob {
  return new Blob([markup], { type: "image/svg+xml;charset=utf-8" });
}

export function downloadSvg(markup: string, base: string): void {
  download(svgBlob(markup), `${base}.svg`);
}

export async function downloadPng(markup: string, base: string): Promise<void> {
  const url = URL.createObjectURL(svgBlob(markup));
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil(image.naturalWidth * PNG_SCALE);
    canvas.height = Math.ceil(image.naturalHeight * PNG_SCALE);
    const context = canvas.getContext("2d");
    if (!context) return;
    context.scale(PNG_SCALE, PNG_SCALE);
    context.drawImage(image, 0, 0);
    const png = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/png"));
    if (png) download(png, `${base}.png`);
  } finally {
    URL.revokeObjectURL(url);
  }
}

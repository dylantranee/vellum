// Export the last good drawing: the SVG as it came from the server, or a PNG
// rasterised from it at twice its size.
import { download } from "./download.js";

const PNG_SCALE = 2;

function svgBlob(markup) {
  return new Blob([markup], { type: "image/svg+xml;charset=utf-8" });
}

export function downloadSvg(markup, base) {
  download(svgBlob(markup), `${base}.svg`);
}

export async function downloadPng(markup, base) {
  const url = URL.createObjectURL(svgBlob(markup));
  try {
    const image = new Image();
    image.src = url;
    await image.decode();
    const canvas = document.createElement("canvas");
    canvas.width = Math.ceil(image.naturalWidth * PNG_SCALE);
    canvas.height = Math.ceil(image.naturalHeight * PNG_SCALE);
    const context = canvas.getContext("2d");
    context.scale(PNG_SCALE, PNG_SCALE);
    context.drawImage(image, 0, 0);
    const png = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
    download(png, `${base}.png`);
  } finally {
    URL.revokeObjectURL(url);
  }
}

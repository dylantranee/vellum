// The sheet: shows the last good drawing. Only the server draws; this module
// places the SVG and says when there is nothing to draw yet.

export function createPreview(sheet) {
  const viewport = sheet.querySelector(".sheet-viewport");
  const canvas = sheet.querySelector(".sheet-canvas");
  const empty = sheet.querySelector(".sheet-empty");
  let svg = null;

  return {
    /** Put a freshly compiled drawing on the sheet. */
    show(markup, summary) {
      canvas.innerHTML = markup;
      svg = markup;
      const drawn = summary ? summary.people + summary.systems + summary.containers : 1;
      empty.hidden = drawn > 0;
      canvas.hidden = drawn === 0;
    },
    /** The SVG markup of the last good drawing, or null before the first one. */
    get svg() {
      return svg;
    },
    viewport,
    canvas,
  };
}

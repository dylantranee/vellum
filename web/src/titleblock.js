// The drawing's title block, pinned to the sheet's corner as on an engineering
// drawing: the file name, the model's counts from the compile summary, and the
// live zoom as a drawing scale. The words live in index.html; this module only
// fills in numbers and picks the singular or plural form it is given there.

const round = (n) => String(Math.round(n * 10) / 10);

/** 0.5 reads 1:2 and 2 reads 2:1, as scales do on drawings. */
export function drawingScale(zoom) {
  return zoom >= 1 ? `${round(zoom)}:1` : `1:${round(1 / zoom)}`;
}

export function createTitleBlock(root) {
  const name = root.querySelector(".tb-name");
  const scale = root.querySelector(".tb-scale");
  const counts = [...root.querySelectorAll("[data-count]")];

  return {
    setName(text) {
      name.textContent = text;
    },
    setSummary(summary) {
      for (const el of counts) {
        const n = summary?.[el.dataset.count];
        el.hidden = n === undefined;
        if (n !== undefined) el.textContent = `${n} ${n === 1 ? el.dataset.one : el.dataset.many}`;
      }
    },
    setZoom(zoom) {
      scale.textContent = drawingScale(zoom);
    },
  };
}

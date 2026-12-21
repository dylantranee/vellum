// "Open the playground" carries a source into the playground (docs/design.md,
// "Landing page": the hero editor's text once the visitor has edited it, or an
// example's source). Links opt in with data-carry (see landing.html.j2).
//
// Slice 6 hook: playgroundHref is where the share codec goes. Until then it opens
// the playground as it is, and carrying a source changes nothing.

/** The URL that opens `source` in the playground. */
export async function playgroundHref(_source: string): Promise<string> {
  return "/playground";
}

/**
 * Make every a[data-carry] open the playground with the source `sourceFor` gives
 * it, or follow its href as usual when that is null. Clicks that open a new tab
 * or window keep their default.
 */
export function carrySources(root: ParentNode, sourceFor: (key: string) => string | null): void {
  for (const link of root.querySelectorAll<HTMLAnchorElement>("a[data-carry]")) {
    link.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const source = sourceFor(link.dataset.carry ?? "");
      if (source === null) return;
      event.preventDefault();
      void playgroundHref(source).then((href) => window.location.assign(href));
    });
  }
}

// "Open the playground" carries a source into the playground (docs/design.md,
// "Landing page": the hero editor's text once the visitor has edited it, or an
// example's source, open on the drawing data-view names). Links opt in with
// data-carry (see landing.html.j2). The source travels in the playground's share
// link (core/share.ts), which loads it as one undoable change.
import { shareHash } from "../core/share.ts";

export async function playgroundHref(source: string, view: string | null = null): Promise<string> {
  return `/playground${await shareHash(source, view)}`;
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
      void playgroundHref(source, link.dataset.view ?? null).then((href) => window.location.assign(href));
    });
  }
}

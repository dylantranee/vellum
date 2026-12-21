// Pure: the playground's tab title. No DOM, so node --test runs it directly.
// The page name comes first so tabs stay apart when cut short (docs/design.md, "Pages").

export const PLAYGROUND_TITLE = "Playground - Vellum";

/** "mangahub.c4 - Playground - Vellum", or the page's own title without a file. */
export function playgroundTitle(fileName: string | null): string {
  return fileName ? `${fileName} - ${PLAYGROUND_TITLE}` : PLAYGROUND_TITLE;
}

// Pure: the file tab's name. Only the stem before ".c4" is renamed; ".c4" stays.

export const EXTENSION = ".c4";

// Characters no common file system allows in a name, and control characters.
const FORBIDDEN = /[/\\:*?"<>|\u0000-\u001f]/;

/** "mangahub" for "mangahub.c4"; a name without ".c4" is all stem. */
export function fileStem(name: string): string {
  return name.endsWith(EXTENSION) ? name.slice(0, -EXTENSION.length) : name;
}

/** The name after typing `typed` as the stem, or `current` when it is empty or invalid. */
export function renamed(current: string, typed: string): string {
  const stem = fileStem(typed.trim());
  if (!stem || FORBIDDEN.test(stem) || /^\.+$/.test(stem)) return current;
  return `${stem}${EXTENSION}`;
}

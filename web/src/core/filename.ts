export const EXTENSION = ".c4";

// Characters no common file system allows in a name, and control characters.
const FORBIDDEN = /[/\\:*?"<>|\u0000-\u001f]/;

export function fileStem(name: string): string {
  return name.endsWith(EXTENSION) ? name.slice(0, -EXTENSION.length) : name;
}

export function renamed(current: string, typed: string): string {
  const stem = fileStem(typed.trim());
  if (!stem || FORBIDDEN.test(stem) || /^\.+$/.test(stem)) return current;
  return `${stem}${EXTENSION}`;
}

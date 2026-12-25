// Pure: pasted lines keep their indentation to each other and move together to where
// they are pasted. A copy often starts after its first line's indentation, so that line
// says little about the others.

const UNIT = 2;

const isBlank = (line: string): boolean => line.trim() === "";
const indentOf = (line: string): number =>
  [.../^[ \t]*/.exec(line)![0]].reduce((n, c) => n + (c === "\t" ? UNIT : 1), 0);

/** The indentation of the pasted text's own level. */
function level(first: string, rest: readonly string[]): number {
  if (indentOf(first) > 0) return Math.min(...[first, ...rest].map(indentOf));
  const indents = rest.map(indentOf);
  const deeper = Number(first.trimEnd().endsWith("{")) - Number(rest[0].trimStart().startsWith("}"));
  return Math.max(0, Math.min(indents[0] - deeper * UNIT, ...indents));
}

/** `text` with its own level at `indent` spaces. The first line has none before it. */
export function reindent(text: string, indent: number): string {
  const [first, ...rest] = text.split(/\r\n?|\n/);
  const written = rest.filter((line) => !isBlank(line));
  if (!written.length) return [first.trimStart(), ...rest].join("\n");
  const from = level(first, written);
  const moved = rest.map((line) =>
    isBlank(line) ? "" : " ".repeat(Math.max(0, indentOf(line) - from + indent)) + line.trimStart(),
  );
  return [first.trimStart(), ...moved].join("\n");
}

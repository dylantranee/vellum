export function didYouMean(suggestion: string, line: number | null | undefined): string {
  return line ? `did you mean '${suggestion}' (line ${line})?` : `did you mean '${suggestion}'?`;
}

export function problemLines(
  message: string,
  suggestion: string | null | undefined,
  line?: number | null,
): string[] {
  return [message];
}

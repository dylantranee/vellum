export function didYouMean(suggestion: string, line: number | null | undefined): string {
  return line ? `did you mean '${suggestion}' (line ${line})?` : `did you mean '${suggestion}'?`;
}

/** What a problem row and its editor tooltip both show, one entry per line. */
export function problemLines(
  message: string,
  suggestion: string | null | undefined,
  line?: number | null,
  hint?: string | null,
): string[] {
  if (hint) return [message, hint];
  return suggestion ? [message, didYouMean(suggestion, line)] : [message];
}

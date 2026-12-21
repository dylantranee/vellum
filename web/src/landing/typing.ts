// The hero's typing schedule: when each source line and each part of the drawing
// appears in the 14 s CSS loop. Pure, so node --test runs it (web/test/typing.test.ts).
//
// A statement or closing brace takes STEP seconds, a blank line half that. A line
// indented at least four spaces deeper than its statement continues it and appears
// with it. A drawing part appears SHOW seconds after its statement starts, so each
// box arrives as its statement finishes typing.

const STEP = 0.5;
const SHOW = 0.3;

export interface TypingSchedule {
  /** Seconds into the loop at which each line of the source appears. */
  lines: number[];
  /** Element id (a node's or boundary's data-id) to the second it appears. */
  elements: Record<string, number>;
  /** "from->to" (an edge label's data-edge) to the second it appears. */
  edges: Record<string, number>;
}

const round = (n: number): number => Math.round(n * 1000) / 1000;
const indent = (line: string): number => line.length - line.trimStart().length;

const RELATIONSHIP = /^\s*([A-Za-z_]\w*)\s*->\s*([A-Za-z_]\w*)/;
const DECLARATION = /^\s*[a-z]+\s+([A-Za-z_]\w*)/;

export function typingSchedule(source: string): TypingSchedule {
  const text = source.endsWith("\n") ? source.slice(0, -1) : source;
  const schedule: TypingSchedule = { lines: [], elements: {}, edges: {} };
  let t = 0;
  let statementIndent: number | null = null;
  let statementAt = 0;
  for (const line of text.split("\n")) {
    if (line.trim() === "") {
      schedule.lines.push(round(t));
      t += STEP / 2;
      continue;
    }
    if (statementIndent !== null && indent(line) >= statementIndent + 4) {
      schedule.lines.push(round(statementAt));
      continue;
    }
    statementIndent = indent(line);
    statementAt = t;
    schedule.lines.push(round(t));
    const relationship = RELATIONSHIP.exec(line);
    const declaration = DECLARATION.exec(line);
    if (relationship) {
      const key = `${relationship[1]}->${relationship[2]}`;
      if (!(key in schedule.edges)) schedule.edges[key] = round(t + SHOW);
    } else if (declaration) {
      schedule.elements[declaration[1]] = round(t + SHOW);
    }
    t += STEP;
  }
  return schedule;
}

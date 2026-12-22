// Pure: what the editor offers at the cursor, read from the lexer's tokens and the
// language reference (GET /language). No language word is written here: keywords,
// attributes, values and placement words all come from the reference.
import type { Token } from "./tokens.ts";

/** The parts of GET /language that completion reads. */
export interface Vocabulary {
  statements: string[];
  attributes: Record<string, { name: string; choices: string[] | null }[]>;
  placement: { directions: string[]; alignments: string[]; gap: string; statements: string[] };
  relationship_arrow: string;
  theme_targets: string[];
  blocks: { open: string; close: string; holds: Record<string, string[]> };
  /** The statements that only stand inside a block. */
  nested: string[];
}

export interface Completion {
  /** Where the typed prefix starts; accepting a word replaces from here to the cursor. */
  from: number;
  words: string[];
}

export interface Declaration {
  /** The declaration as written: `container backend "Backend"`. */
  text: string;
  /** 1-based. */
  line: number;
}

export interface Template {
  from: number;
  /** In CodeMirror's snippet syntax: `${name}` is a tab stop. */
  template: string;
}

// Characters of a word being typed: ids, keywords and hyphenated placement words.
const WORD = /[A-Za-z0-9_-]/;
const WORD_START = /^[A-Za-z_]/;

/** The words that start with `prefix`, ignoring case, in their given order. */
export function matching(words: readonly string[], prefix: string): string[] {
  const lower = prefix.toLowerCase();
  return [...new Set(words)].filter((w) => w.toLowerCase().startsWith(lower));
}

const topLevel = (v: Vocabulary): string[] => v.statements.filter((word) => !v.nested.includes(word));

const isLiteral = (token: Token | undefined, words: readonly string[]): boolean =>
  token?.kind === "literal" && words.includes(token.text);

const indentOf = (text: string, pos: number): number => {
  const start = text.lastIndexOf("\n", pos - 1) + 1;
  return /^[ \t]*/.exec(text.slice(start))![0].length;
};

const atLineStart = (text: string, pos: number): boolean =>
  /^[ \t]*$/.test(text.slice(text.lastIndexOf("\n", pos - 1) + 1, pos));

/** The declared element ids, each with the tokens of its declaration. */
function declarations(tokens: readonly Token[], v: Vocabulary): Map<string, Token[]> {
  const code = tokens.filter((t) => t.kind !== "comment");
  const found = new Map<string, Token[]>();
  code.forEach((token, i) => {
    // `theme container color=...` names a kind, not an element: two keywords in a row.
    if (!isLiteral(token, v.theme_targets) || isLiteral(code[i - 1], v.statements)) return;
    const id = code[i + 1];
    if (id?.kind !== "id" || found.has(id.text)) return;
    const name = code[i + 2]?.kind === "string" ? [code[i + 2]] : [];
    found.set(id.text, [token, id, ...name]);
  });
  return found;
}

const sortedIds = (tokens: readonly Token[], v: Vocabulary, except?: string): string[] =>
  [...declarations(tokens, v).keys()].filter((id) => id !== except).sort();

/** Where the typed word starts, or null inside a string or a comment. */
function wordStart(text: string, tokens: readonly Token[], pos: number): number | null {
  let end = 0;
  for (const t of tokens) {
    if (t.kind === "comment" && t.from < pos && pos <= t.to) return null;
    if (t.kind === "string" && t.from < pos && pos < t.to) return null;
    if (t.to <= pos) end = Math.max(end, t.to);
  }
  let from = pos;
  while (from > 0 && WORD.test(text[from - 1])) from -= 1;
  // An opening quote the lexer could not close yet: the cursor is in a string.
  if (text.slice(end, from).includes('"')) return null;
  return from;
}

interface Context {
  /** Code tokens before the typed word. */
  before: Token[];
  /** Index in `before` where the current statement starts (before.length when none). */
  start: number;
  /** The keyword of the statement whose block the cursor is in, if any. */
  owner: string | null;
}

function contextOf(tokens: readonly Token[], from: number, v: Vocabulary): Context {
  const before = tokens.filter((t) => t.kind !== "comment" && t.to <= from);
  const { open, close } = v.blocks;
  const opened: number[] = [];
  before.forEach((t, i) => {
    if (t.kind !== "literal") return;
    if (t.text === open) opened.push(i);
    else if (t.text === close) opened.pop();
  });
  const blockAt = opened.at(-1);
  let owner: string | null = null;
  if (blockAt !== undefined) {
    for (let j = blockAt - 1; j >= 0 && owner === null; j -= 1) {
      if (isLiteral(before[j], v.statements)) owner = before[j].text;
    }
  }

  let start = before.length;
  for (let j = before.length - 1; j >= 0; j -= 1) {
    const t = before[j];
    if (t.kind === "literal" && (t.text === open || t.text === close)) break;
    if (isLiteral(t, v.statements)) {
      start = isLiteral(before[j - 1], v.statements) ? j - 1 : j;
      break;
    }
    if (t.kind === "literal" && t.text === v.relationship_arrow && before[j - 1]?.kind === "id") {
      start = j - 1;
      break;
    }
  }
  return { before, start, owner };
}

/** The declaration kind a statement's tokens make: a keyword, or the relationship. */
function kindOf(statement: readonly Token[], v: Vocabulary): string {
  if (statement[0].kind === "literal") return statement[0].text;
  return Object.keys(v.attributes).find((k) => !v.statements.includes(k)) ?? "";
}

/** Whether the statement has its fixed head (keyword id "Name", or a -> b "label"). */
function headDone(statement: readonly Token[], kind: string, v: Vocabulary): boolean {
  if (!v.statements.includes(kind)) return statement.length >= 4 && statement[3].kind === "string";
  if (!v.theme_targets.includes(kind)) return statement.length >= 2;
  return statement.length >= 3 && statement[1].kind === "id" && statement[2].kind === "string";
}

function propertyWords(statement: readonly Token[], kind: string, v: Vocabulary): string[] | null {
  const last = statement.at(-1)!;
  const { directions, alignments, gap } = v.placement;
  if (!headDone(statement, kind, v)) {
    // `theme |`: the kinds a theme can style.
    return statement.length === 1 && !v.theme_targets.includes(kind) && v.statements.includes(kind)
      ? v.theme_targets
      : null;
  }
  if (last.kind === "literal" && last.text === gap) return null;
  const used = new Set(statement.filter((_, i) => statement[i + 1]?.text === "=").map((t) => t.text));
  const attributes = (v.attributes[kind] ?? []).map((a) => a.name).filter((n) => !used.has(n));
  if (!v.placement.statements.includes(kind)) return attributes;
  const afterDirection = isLiteral(statement.at(-2), directions) && last.kind === "id";
  return [...attributes, ...directions, ...alignments, ...(afterDirection && !used.has(gap) ? [gap] : [])];
}

/** The completions at `pos`, or null when nothing fits. */
export function completeAt(
  text: string,
  tokens: readonly Token[],
  pos: number,
  v: Vocabulary,
  explicit = false,
): Completion | null {
  const from = wordStart(text, tokens, pos);
  if (from === null) return null;
  const prefix = text.slice(from, pos);
  if (prefix && !WORD_START.test(prefix)) return null;

  const { before, start, owner } = contextOf(tokens, from, v);
  const statement = before.slice(start);
  const last = before.at(-1);
  const offer = (words: readonly string[] | null, always = false): Completion | null => {
    if (!words || (!prefix && !explicit && !always)) return null;
    const found = matching(words, prefix);
    return found.length ? { from, words: found } : null;
  };

  const lineStart = atLineStart(text, from);
  const continues =
    statement.length > 0 && lineStart && indentOf(text, from) > indentOf(text, statement[0].from);
  if (statement.length === 0 || (lineStart && !continues)) {
    if (owner !== null) return offer(v.blocks.holds[owner] ?? []);
    return offer([...topLevel(v), ...sortedIds(tokens, v)]);
  }

  const kind = kindOf(statement, v);
  if (last?.kind === "literal" && last.text === "=") {
    const attribute = before.at(-2)?.text;
    const choices = (v.attributes[kind] ?? []).find((a) => a.name === attribute)?.choices;
    return offer(choices ?? null, true);
  }
  const own = statement[1]?.kind === "id" && v.statements.includes(kind) ? statement[1].text : undefined;
  if (isLiteral(last, [...v.placement.directions, ...v.placement.alignments])) {
    return offer(sortedIds(tokens, v, own));
  }
  if (last?.kind === "literal" && last.text === v.relationship_arrow) return offer(sortedIds(tokens, v));
  if (last?.kind === "axis") return offer([...v.placement.directions, ...v.placement.alignments]);
  return offer(propertyWords(statement, kind, v));
}

/** The declaration of the id under `pos`, or null when it is not a declared id. */
export function declarationAt(text: string, tokens: readonly Token[], pos: number, v: Vocabulary): Declaration | null {
  const code = tokens.filter((t) => t.kind !== "comment");
  const i = code.findIndex((t) => t.kind === "id" && t.from <= pos && pos <= t.to);
  if (i < 0) return null;
  const token = code[i];
  // An attribute name or an attribute's value, not a reference.
  if (code[i + 1]?.text === "=" || code[i - 1]?.text === "=") return null;
  const declaration = declarations(tokens, v).get(token.text);
  if (!declaration || declaration[1] === token) return null;
  return {
    text: declaration.map((t) => t.text).join(" "),
    line: text.slice(0, declaration[0].from).split("\n").length,
  };
}

/**
 * The template for an element keyword just typed at the start of a line:
 * `container ${id} "${Name}" shape=${box}`, with the first enum attribute and its
 * first value, and an empty block for a statement that holds others and is not
 * usually held itself.
 */
export function templateAt(text: string, tokens: readonly Token[], pos: number, v: Vocabulary): Template | null {
  const from = wordStart(text, tokens, pos);
  if (from === null || WORD.test(text[pos] ?? "") || !atLineStart(text, from)) return null;
  const word = text.slice(from, pos);
  if (!v.statements.includes(word) || !v.theme_targets.includes(word)) return null;
  const { owner } = contextOf(tokens, from, v);
  if (!(owner !== null ? (v.blocks.holds[owner] ?? []) : topLevel(v)).includes(word)) return null;

  const parts = [word, "${id}", '"${Name}"'];
  const choice = (v.attributes[word] ?? []).find((a) => a.choices?.length);
  if (choice) parts.push(`${choice.name}=\${${choice.choices![0]}}`);
  const held = Object.values(v.blocks.holds).some((words) => words.includes(word));
  if (v.blocks.holds[word]?.length && !held) parts.push(`${v.blocks.open}\n\t\${}\n${v.blocks.close}`);
  return { from, template: parts.join(" ") };
}

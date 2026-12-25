// Pure: what the editor offers at the cursor, read from the lexer's tokens and the
// language reference (GET /language). No language word is written here: keywords,
// attributes, values and placement words all come from the reference.
import type { Token } from "./tokens.ts";

export interface Vocabulary {
  statements: string[];
  attributes: Record<string, { name: string; choices: string[] | null; example?: string | null }[]>;
  placement: { directions: string[]; alignments: string[]; gap: string; statements: string[] };
  relationship_arrow: string;
  theme_targets: string[];
  blocks: { open: string; close: string; holds: Record<string, string[]> };
  nested: string[];
  views: { keyword: string; kinds: Record<string, string | null>; hide: string; sides: { name: string; choices: string[] | null }[] };
}

export interface Completion {
  /** Where the typed prefix starts. */
  from: number;
  words: string[];
}

export interface Declaration {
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

export function matching(words: readonly string[], prefix: string): string[] {
  const lower = prefix.toLowerCase();
  return [...new Set(words)].filter((w) => w.toLowerCase().startsWith(lower));
}

const topLevel = (v: Vocabulary): string[] => [
  ...v.statements.filter((word) => !v.nested.includes(word)),
  v.views.keyword,
];

const starters = (v: Vocabulary): string[] => [...v.statements, v.views.keyword];

const placementWords = (v: Vocabulary): string[] => [...v.placement.directions, ...v.placement.alignments];

const isLiteral = (token: Token | undefined, words: readonly string[]): boolean =>
  token?.kind === "literal" && words.includes(token.text);

const indentOf = (text: string, pos: number): number => {
  const start = text.lastIndexOf("\n", pos - 1) + 1;
  return /^[ \t]*/.exec(text.slice(start))![0].length;
};

const atLineStart = (text: string, pos: number): boolean =>
  /^[ \t]*$/.test(text.slice(text.lastIndexOf("\n", pos - 1) + 1, pos));

function declarations(tokens: readonly Token[], v: Vocabulary): Map<string, Token[]> {
  const code = tokens.filter((t) => t.kind !== "comment");
  const found = new Map<string, Token[]>();
  code.forEach((token, i) => {
    // `theme container color=...` names a kind, not an element: two keywords in a row.
    if (!isLiteral(token, v.theme_targets) || isLiteral(code[i - 1], starters(v))) return;
    const id = code[i + 1];
    if (id?.kind !== "id" || found.has(id.text)) return;
    const name = code[i + 2]?.kind === "string" ? [code[i + 2]] : [];
    found.set(id.text, [token, id, ...name]);
  });
  return found;
}

const sortedIds = (tokens: readonly Token[], v: Vocabulary, except?: string): string[] =>
  [...declarations(tokens, v).keys()].filter((id) => id !== except).sort();

const idsOfKind = (tokens: readonly Token[], v: Vocabulary, kind: string): string[] =>
  [...declarations(tokens, v)]
    .filter(([, [keyword]]) => keyword.text === kind)
    .map(([id]) => id)
    .sort();

/** Null inside a string or a comment. */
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
  /** Index in `before`; before.length when there is no current statement. */
  start: number;
  /** The statement whose block the cursor is in, up to its brace. */
  block: Token[] | null;
}

/** The line starts at an element or `hide` that is not part of the line before. */
function viewLineStart(line: readonly Token[], v: Vocabulary): number {
  const { hide } = v.views;
  const takesNext = [...placementWords(v), v.relationship_arrow, hide, "="];
  return line.findLastIndex((token, i) => {
    if (isLiteral(token, [hide])) return true;
    return token.kind === "id" && line[i + 1]?.text !== "=" && !isLiteral(line[i - 1], takesNext);
  });
}

/** In the braces of an element, where a line `db right-of lib` places one for its drawing. */
function placementLineStart(before: readonly Token[], text: string, from: number, v: Vocabulary): number | null {
  const lineFrom = text.lastIndexOf("\n", from - 1) + 1;
  const first = before.findIndex((token) => token.from >= lineFrom);
  if (first < 0 || before[first].kind !== "id") return null;
  if (isLiteral(before[first - 1], [...placementWords(v), v.relationship_arrow, "="])) return null;
  return isLiteral(before[first + 1], [v.relationship_arrow, "="]) ? null : first;
}

function contextOf(text: string, tokens: readonly Token[], from: number, v: Vocabulary): Context {
  const before = tokens.filter((t) => t.kind !== "comment" && t.to <= from);
  const { open, close } = v.blocks;
  const opened: number[] = [];
  before.forEach((t, i) => {
    if (t.kind !== "literal") return;
    if (t.text === open) opened.push(i);
    else if (t.text === close) opened.pop();
  });
  const brace = opened.at(-1);
  let block: Token[] | null = null;
  if (brace !== undefined) {
    let head = before.slice(0, brace).findLastIndex((t) => isLiteral(t, starters(v)));
    // `view container x` names a kind, not a declaration.
    if (isLiteral(before[head - 1], [v.views.keyword])) head -= 1;
    if (head >= 0) block = before.slice(head, brace);
  }
  if (block && brace !== undefined && isLiteral(block[0], [v.views.keyword])) {
    const line = viewLineStart(before.slice(brace + 1), v);
    return { before, start: line < 0 ? before.length : brace + 1 + line, block };
  }

  if (block && isLiteral(block[0], v.theme_targets)) {
    const line = placementLineStart(before, text, from, v);
    if (line !== null) return { before, start: line, block };
  }

  let start = before.length;
  for (let j = before.length - 1; j >= 0; j -= 1) {
    const t = before[j];
    if (t.kind === "literal" && (t.text === open || t.text === close)) break;
    if (isLiteral(t, starters(v))) {
      start = isLiteral(before[j - 1], starters(v)) ? j - 1 : j;
      break;
    }
    if (t.kind === "literal" && t.text === v.relationship_arrow && before[j - 1]?.kind === "id") {
      start = j - 1;
      break;
    }
  }
  return { before, start, block };
}

/** The one kind that is not a statement is the relationship. */
function kindOf(statement: readonly Token[], v: Vocabulary): string {
  if (statement[0].kind === "literal") return statement[0].text;
  return Object.keys(v.attributes).find((k) => !v.statements.includes(k)) ?? "";
}

/** The fixed head is keyword id "Name", or a -> b "label". */
function headDone(statement: readonly Token[], kind: string, v: Vocabulary): boolean {
  if (!v.statements.includes(kind)) return statement.length >= 4 && statement[3].kind === "string";
  if (!v.theme_targets.includes(kind)) return statement.length >= 2;
  return statement.length >= 3 && statement[1].kind === "id" && statement[2].kind === "string";
}

const usedAttributes = (statement: readonly Token[]): Set<string> =>
  new Set(statement.filter((_, i) => statement[i + 1]?.text === "=").map((t) => t.text));

function morePlacement(statement: readonly Token[], v: Vocabulary): string[] {
  const afterDirection = isLiteral(statement.at(-2), v.placement.directions) && statement.at(-1)?.kind === "id";
  return [...placementWords(v), ...(afterDirection ? [v.placement.gap] : [])];
}

function propertyWords(statement: readonly Token[], kind: string, v: Vocabulary): string[] | null {
  const last = statement.at(-1)!;
  if (!headDone(statement, kind, v)) {
    // `theme |`: the kinds a theme can style.
    return statement.length === 1 && !v.theme_targets.includes(kind) && v.attributes[kind]?.length && v.statements.includes(kind)
      ? v.theme_targets
      : null;
  }
  if (isLiteral(last, [v.placement.gap])) return null;
  const used = usedAttributes(statement);
  const attributes = (v.attributes[kind] ?? []).map((a) => a.name).filter((n) => !used.has(n));
  if (!v.placement.statements.includes(kind)) return attributes;
  return [...attributes, ...morePlacement(statement, v)];
}

function viewHeadWords(statement: readonly Token[], tokens: readonly Token[], v: Vocabulary): string[] | null {
  if (statement.length === 1) return Object.keys(v.views.kinds);
  const scope = statement.length === 2 ? v.views.kinds[statement[1].text] : null;
  return scope ? idsOfKind(tokens, v, scope) : null;
}

function viewLineWords(line: readonly Token[], scope: string | undefined, tokens: readonly Token[], v: Vocabulary): string[] | null {
  const { hide, sides } = v.views;
  const last = line.at(-1)!;
  if (isLiteral(line[0], [hide])) return line.length === 1 ? sortedIds(tokens, v, scope) : null;
  if (isLiteral(last, [v.relationship_arrow])) return sortedIds(tokens, v);
  if (isLiteral(line[1], [v.relationship_arrow])) {
    const used = usedAttributes(line);
    return sides.map((a) => a.name).filter((name) => !used.has(name));
  }
  if (isLiteral(last, placementWords(v))) return sortedIds(tokens, v, line[0].text);
  if (isLiteral(last, [v.placement.gap, "="])) return null;
  return last.kind === "axis" ? placementWords(v) : morePlacement(line, v);
}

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

  const { before, start, block } = contextOf(text, tokens, from, v);
  const statement = before.slice(start);
  const last = before.at(-1);
  const offer = (words: readonly string[] | null, always = false): Completion | null => {
    if (!words || (!prefix && !explicit && !always)) return null;
    // An open list would take the Enter that ends the line, or turn `web` into `web2`.
    if (!explicit && words.includes(prefix)) return null;
    const found = matching(words, prefix);
    return found.length ? { from, words: found } : null;
  };

  const lineStart = atLineStart(text, from);
  const continues =
    statement.length > 0 && lineStart && indentOf(text, from) > indentOf(text, statement[0].from);
  const inView = isLiteral(block?.[0], [v.views.keyword]);
  const viewHead = isLiteral(statement[0], [v.views.keyword]);
  // A view's kind and scope stand on its own line.
  if (statement.length === 0 || (lineStart && (!continues || viewHead))) {
    if (inView) return offer([v.views.hide, ...sortedIds(tokens, v)]);
    if (block !== null) return offer([...(v.blocks.holds[block[0].text] ?? []), ...sortedIds(tokens, v)]);
    return offer([...topLevel(v), ...sortedIds(tokens, v)]);
  }

  if (viewHead) return offer(viewHeadWords(statement, tokens, v));

  const kind = kindOf(statement, v);
  if (last?.kind === "literal" && last.text === "=") {
    const attribute = before.at(-2)?.text;
    const attributes = inView ? v.views.sides : (v.attributes[kind] ?? []);
    return offer(attributes.find((a) => a.name === attribute)?.choices ?? null, true);
  }
  if (statement[0].kind === "id" && !isLiteral(statement[1], [v.relationship_arrow])) {
    return offer(viewLineWords(statement, undefined, tokens, v));
  }
  if (inView) return offer(viewLineWords(statement, block?.[2]?.text, tokens, v));
  const own = statement[1]?.kind === "id" && v.statements.includes(kind) ? statement[1].text : undefined;
  if (isLiteral(last, placementWords(v))) {
    return offer(sortedIds(tokens, v, own));
  }
  if (last?.kind === "literal" && last.text === v.relationship_arrow) return offer(sortedIds(tokens, v));
  if (last?.kind === "axis") return offer(placementWords(v));
  return offer(propertyWords(statement, kind, v));
}

export function declarationAt(text: string, tokens: readonly Token[], pos: number, v: Vocabulary): Declaration | null {
  const code = tokens.filter((t) => t.kind !== "comment");
  const i = code.findIndex((t) => t.kind === "id" && t.from <= pos && pos <= t.to);
  if (i < 0) return null;
  const token = code[i];
  // An attribute name or an attribute's value, not a reference.
  if (code[i + 1]?.text === "=" || code[i - 1]?.text === "=") return null;
  if (isLiteral(code[i - 1], [v.views.keyword])) return null;
  const declaration = declarations(tokens, v).get(token.text);
  if (!declaration || declaration[1] === token) return null;
  return {
    text: declaration.map((t) => t.text).join(" "),
    line: text.slice(0, declaration[0].from).split("\n").length,
  };
}

/**
 * `container ${id} "${Name}" shape=${box}` for an element, with its first enum attribute;
 * `group "${Name}" { }` for a statement that holds others without being an element.
 */
export function templateAt(text: string, tokens: readonly Token[], pos: number, v: Vocabulary): Template | null {
  const from = wordStart(text, tokens, pos);
  if (from === null || WORD.test(text[pos] ?? "") || !atLineStart(text, from)) return null;
  const word = text.slice(from, pos);
  const element = v.theme_targets.includes(word);
  if (!v.statements.includes(word) || !(element || v.blocks.holds[word])) return null;
  const { block } = contextOf(text, tokens, from, v);
  if (!(block ? (v.blocks.holds[block[0].text] ?? []) : topLevel(v)).includes(word)) return null;

  const parts = [word, ...(element ? ["${id}"] : []), '"${Name}"'];
  const choice = (v.attributes[word] ?? []).find((a) => a.choices?.length && !a.example);
  if (choice) parts.push(`${choice.name}=\${${choice.choices![0]}}`);
  const held = Object.entries(v.blocks.holds).some(([by, words]) => v.theme_targets.includes(by) && words.includes(word));
  if (v.blocks.holds[word]?.length && !held) parts.push(`${v.blocks.open}\n\t\${}\n${v.blocks.close}`);
  return { from, template: parts.join(" ") };
}

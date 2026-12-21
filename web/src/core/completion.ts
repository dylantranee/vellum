import type { Token } from "./tokens.ts";

export interface Vocabulary {
  statements: string[];
  attributes: Record<string, { name: string; choices: string[] | null }[]>;
  placement: { directions: string[]; alignments: string[]; gap: string; statements: string[] };
  relationship_arrow: string;
  theme_targets: string[];
  blocks: { open: string; close: string; holds: Record<string, string[]> };
}

export interface Completion {
  from: number;
  words: string[];
}

export function completeAt(_t: string, _k: readonly Token[], _p: number, _v: Vocabulary, _e = false): Completion | null {
  return null;
}

export function matching(_words: readonly string[], _prefix: string): string[] {
  return [];
}

export function declarationAt(_t: string, _k: readonly Token[], _p: number, _v: Vocabulary): { text: string; line: number } | null {
  return { text: "", line: 0 };
}

export function templateAt(_t: string, _k: readonly Token[], _p: number, _v: Vocabulary): { from: number; template: string } | null {
  return { from: 0, template: "" };
}

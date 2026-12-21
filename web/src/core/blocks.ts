// Pure: the `{ ... }` blocks of the source, for folding and the indent guide.
import type { Token } from "./tokens.ts";

export interface Block {
  /** Offsets of the opening and the closing brace. */
  open: number;
  close: number;
}

/** Matched blocks in the order they close; an unclosed one is left out. */
export function blocks(tokens: readonly Token[], open: string, close: string): Block[] {
  const found: Block[] = [];
  const stack: number[] = [];
  for (const token of tokens) {
    if (token.kind !== "literal") continue;
    if (token.text === open) stack.push(token.from);
    else if (token.text === close && stack.length) found.push({ open: stack.pop()!, close: token.from });
  }
  return found;
}

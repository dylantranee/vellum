import type { Token } from "./tokens.ts";

export interface Block {
  /** Offsets of the two braces. */
  open: number;
  close: number;
}

/** In the order they close; an unclosed one is left out. */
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

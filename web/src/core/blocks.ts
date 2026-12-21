import type { Token } from "./tokens.ts";

export interface Block {
  open: number;
  close: number;
}

export function blocks(_tokens: readonly Token[], _open: string, _close: string): Block[] {
  return [];
}

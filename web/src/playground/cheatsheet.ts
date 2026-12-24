// The "Syntax" panel, rendered entirely from GET /language, which the server builds
// from the parser's own tables. "?" opens it beside the editor (a sheet from the
// bottom on phones); Esc or Close shuts it and returns focus to "?".
import { cheatSections, type CheatLine } from "../core/cheatsheet.ts";
import { fetchLanguage, type LanguageReference } from "../shared/api.ts";
import { required } from "../shared/dom.ts";
import { tokenSpans } from "../shared/highlight.ts";

const el = <K extends keyof HTMLElementTagNameMap>(
  tag: K,
  className: string,
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children);
  return node;
};

function highlighted(code: string): (Node | string)[] {
  const parts: (Node | string)[] = [];
  let end = 0;
  for (const [from, to, cls] of tokenSpans(code)) {
    parts.push(code.slice(end, from), el("span", cls, code.slice(from, to)));
    end = to;
  }
  return [...parts, code.slice(end)];
}

function row({ code, heading, choices }: CheatLine): HTMLElement {
  if (heading) return el("h4", "", code);
  if (choices) return el("div", "cs-row", el("code", "cs-choices", code));
  return el("div", "cs-row", el("code", "", ...highlighted(code)));
}

function renderReference(reference: LanguageReference): HTMLElement[] {
  return cheatSections(reference).map(({ title, lines }) =>
    el("section", "cs-group", el("h3", "", title), ...lines.map(row)),
  );
}

export interface CheatSheet {
  readonly isOpen: boolean;
  setOpen(open: boolean): void;
}

export function createCheatSheet(panel: HTMLElement, toggle: HTMLElement, onToggle: (open: boolean) => void): CheatSheet {
  const body = required(panel, ".cs-body");
  const close = required(panel, ".cs-close");
  let loaded: Promise<void> | null = null;

  function load(): Promise<void> {
    loaded ??= fetchLanguage()
      .then((reference) => body.replaceChildren(...renderReference(reference)))
      .catch(() => {
        loaded = null;
        body.replaceChildren(el("p", "cs-error", panel.dataset.unreachable ?? ""));
      });
    return loaded;
  }

  const isOpen = (): boolean => panel.classList.contains("is-open");

  function setOpen(open: boolean): void {
    panel.classList.toggle("is-open", open);
    panel.inert = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) void load();
    onToggle(open);
  }

  setOpen(false);
  toggle.addEventListener("click", () => setOpen(!isOpen()));
  close.addEventListener("click", () => {
    setOpen(false);
    toggle.focus();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !isOpen()) return;
    const inside = panel.contains(document.activeElement) || document.activeElement === toggle;
    if (!inside) return;
    setOpen(false);
    toggle.focus();
  });
  return {
    get isOpen() {
      return isOpen();
    },
    setOpen,
  };
}

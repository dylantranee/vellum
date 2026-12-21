// The syntax cheat sheet, rendered entirely from GET /language. The server builds
// that reference from the parser's own tables, so this module holds no language
// words: it lays out whatever statements, attributes and placement words it gets.
import { fetchJson, type AttributeReference, type LanguageReference } from "../shared/api.ts";
import { required } from "../shared/dom.ts";

/** A value in the reference: a word, a list of alternatives, or a group of either. */
type Value = string | number | boolean | readonly Value[];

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
const code = (text: string): HTMLElement => el("code", "", text);

/** A JSON key as a sentence-case label: "some_key" reads "Some key". */
const label = (key: string): string => {
  const words = key.replaceAll("_", " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
};

/** Alternatives as code, separated by a quiet "|". */
function values(value: Value): HTMLElement[] {
  const list = Array.isArray(value) ? value : [value];
  return list.flatMap((v, i) => (i ? [el("span", "cs-or", " | "), code(String(v))] : [code(String(v))]));
}

function attributeLine({ name, choices }: AttributeReference): HTMLElement {
  const rhs = choices ? values(choices) : [el("span", "cs-any", "…")];
  return el("li", "", el("span", "cs-name", code(name)), el("span", "cs-or", " = "), ...rhs);
}

function group(kind: string, list: readonly AttributeReference[], isStatement: boolean): HTMLElement {
  return el(
    "section",
    "cs-group",
    el("h3", isStatement ? "cs-keyword" : "cs-kind", code(kind)),
    el("ul", "cs-list", ...list.map(attributeLine)),
  );
}

function definitions(entries: [string, Value][]): HTMLElement {
  const dl = el("dl", "cs-defs");
  for (const [key, value] of entries) dl.append(el("dt", "", label(key)), el("dd", "", ...values(value)));
  return dl;
}

export function renderReference(reference: LanguageReference): HTMLElement[] {
  const { statements, attributes, ...rest } = reference;
  const byKind = Object.entries(attributes);
  const parts = [
    ...statements.map((kind) => group(kind, attributes[kind] ?? [], true)),
    ...byKind.filter(([kind]) => !statements.includes(kind)).map(([kind, list]) => group(kind, list, false)),
  ];
  // Everything else (placement words, the arrow, ...) as labelled definitions, so a
  // new field in the reference shows up without an edit here.
  for (const [key, value] of Object.entries(rest) as [string, Value | Record<string, Value> | null][]) {
    if (value == null) continue;
    if (typeof value === "object" && !Array.isArray(value)) {
      parts.push(el("section", "cs-group", el("h3", "cs-heading", label(key)), definitions(Object.entries(value))));
    } else {
      parts.push(el("section", "cs-group", definitions([[key, value as Value]])));
    }
  }
  return parts;
}

export function createCheatSheet(panel: HTMLElement, toggle: HTMLElement): void {
  const body = required(panel, ".cs-body");
  let loaded: Promise<void> | null = null;

  function load(): Promise<void> {
    loaded ??= fetchJson<LanguageReference>("/language")
      .then((reference) => body.replaceChildren(...renderReference(reference)))
      .catch(() => {
        loaded = null;
        body.replaceChildren(el("p", "cs-error", panel.dataset.unreachable ?? ""));
      });
    return loaded;
  }

  function setOpen(open: boolean): void {
    panel.classList.toggle("is-open", open);
    panel.inert = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) void load();
  }

  setOpen(false);
  toggle.addEventListener("click", () => setOpen(!panel.classList.contains("is-open")));
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !panel.classList.contains("is-open")) return;
    const inside = panel.contains(document.activeElement);
    setOpen(false);
    if (inside) toggle.focus();
  });
}

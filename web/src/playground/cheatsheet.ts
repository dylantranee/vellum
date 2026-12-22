// The "Syntax" panel, rendered entirely from GET /language. The server builds that
// reference from the parser's own tables, so this module holds no language words:
// it lays out whatever statements, attributes and placement words it gets, one
// group per element kind, then relationships, placement and views.
// "?" opens it beside the editor (a sheet from the bottom on phones); Esc or Close
// shuts it and returns focus to "?".
import { fetchLanguage, type AttributeReference, type LanguageReference } from "../shared/api.ts";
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

/** A JSON key as a sentence-case label: "some_key" reads "Some key". */
const label = (key: string): string => {
  const words = key.replaceAll("_", " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
};

const alternatives = (value: Value): string => (Array.isArray(value) ? value.map(String).join(" | ") : String(value));

/** One line of the panel: a word in bold and, after it, what may follow. */
function row(name: string, value = ""): HTMLElement {
  return el("div", "cs-row", el("code", "cs-name", name), el("code", "cs-value", value));
}

/** An enum attribute lists its choices; a free-form one shows an example value. */
const attributeRow = ({ name, choices, example }: AttributeReference): HTMLElement =>
  row(name, choices ? alternatives(choices) : (example ?? ""));

function group(heading: (Node | string)[], rows: HTMLElement[]): HTMLElement {
  return el("section", "cs-group", el("h3", "", ...heading), ...rows);
}

export function renderReference(reference: LanguageReference): HTMLElement[] {
  // theme_targets is left out of the panel: the element kinds already head their own groups.
  // Of blocks, only what a statement without attributes holds is shown; the rest and
  // nested are for the editor's templates and completion.
  const {
    statements,
    attributes,
    placement,
    relationship_arrow,
    theme_targets: _,
    blocks,
    nested: __,
    views,
    ...rest
  } = reference;
  const parts: HTMLElement[] = [];
  for (const kind of statements) {
    const rows = (attributes[kind] ?? []).map(attributeRow);
    const held = blocks?.holds[kind];
    if (!rows.length && held) rows.push(row(`${blocks.open} ${blocks.close}`, alternatives(held)));
    parts.push(group([kind], rows));
  }
  for (const [kind, list] of Object.entries(attributes)) {
    if (statements.includes(kind)) continue;
    // The one kind that is not a statement is the arrow between two elements.
    const arrow = relationship_arrow ? [el("code", "cs-value", ` a ${relationship_arrow} b`)] : [];
    parts.push(group([kind, ...arrow], list.map(attributeRow)));
  }
  if (placement) {
    parts.push(
      group(
        [label("placement")],
        [
          row("", alternatives(placement.directions)),
          row("", alternatives(placement.alignments)),
          row(placement.gap, placement.gap_example ?? ""),
          row(placement.axes.map((axis) => `${axis}:`).join(" "), (placement.axis_examples ?? []).join(" ")),
        ],
      ),
    );
  }
  if (views) {
    const kinds = Object.entries(views.kinds).map(([kind, scope]) => row(kind, scope ?? ""));
    parts.push(group([views.keyword], [...kinds, row(views.hide), ...views.sides.map(attributeRow)]));
  }
  // Anything newer in the reference shows up as labelled lines, without an edit here.
  for (const [key, value] of Object.entries(rest) as [string, Value | Record<string, Value> | null][]) {
    if (value == null) continue;
    const entries = typeof value === "object" && !Array.isArray(value) ? Object.entries(value) : [[key, value] as const];
    parts.push(group([label(key)], entries.map(([k, v]) => row(label(k), alternatives(v as Value)))));
  }
  return parts;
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

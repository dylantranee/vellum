// The syntax cheat sheet, rendered entirely from GET /language. The server builds
// that reference from the parser's own tables, so this module holds no language
// words: it lays out whatever statements, attributes and placement words it gets.

const el = (tag, className, ...children) => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children);
  return node;
};
const code = (text) => el("code", "", text);

/** A JSON key as a sentence-case label: "some_key" reads "Some key". */
const label = (key) => {
  const words = key.replaceAll("_", " ");
  return words.charAt(0).toUpperCase() + words.slice(1);
};

/** Accept [name, choices] pairs or {name, choices} objects. */
const attribute = (item) =>
  Array.isArray(item) ? { name: item[0], choices: item[1] ?? null } : { name: item.name, choices: item.choices ?? null };

/** Accept {kind: [...]} or [{kind, attributes}]. */
const kinds = (attributes) =>
  Array.isArray(attributes) ? attributes.map((k) => [k.kind, k.attributes]) : Object.entries(attributes ?? {});

/** Alternatives as code, separated by a quiet "|". */
function values(value) {
  const list = Array.isArray(value) ? value : [value];
  return list.flatMap((v, i) => (i ? [el("span", "cs-or", " | "), code(String(v))] : [code(String(v))]));
}

function attributeLine({ name, choices }) {
  const rhs = choices ? values(choices) : [el("span", "cs-any", "…")];
  return el("li", "", el("span", "cs-name", code(name)), el("span", "cs-or", " = "), ...rhs);
}

function group(kind, list, isStatement) {
  return el(
    "section",
    "cs-group",
    el("h3", isStatement ? "cs-keyword" : "cs-kind", code(kind)),
    el("ul", "cs-list", ...list.map(attribute).map(attributeLine)),
  );
}

function definitions(entries) {
  const dl = el("dl", "cs-defs");
  for (const [key, value] of entries) dl.append(el("dt", "", label(key)), el("dd", "", ...values(value)));
  return dl;
}

export function renderReference(reference) {
  const statements = reference.statements ?? [];
  const byKind = kinds(reference.attributes);
  const listed = new Set(byKind.map(([kind]) => kind));
  const parts = [
    ...statements.map((kind) =>
      group(kind, byKind.find(([k]) => k === kind)?.[1] ?? [], true),
    ),
    ...byKind.filter(([kind]) => !statements.includes(kind)).map(([kind, list]) => group(kind, list, false)),
  ];
  const rest = Object.entries(reference).filter(
    ([key, value]) => key !== "statements" && key !== "attributes" && !listed.has(key) && value != null,
  );
  for (const [key, value] of rest) {
    if (typeof value === "object" && !Array.isArray(value)) {
      parts.push(el("section", "cs-group", el("h3", "cs-heading", label(key)), definitions(Object.entries(value))));
    } else {
      parts.push(el("section", "cs-group", definitions([[key, value]])));
    }
  }
  return parts;
}

export function createCheatSheet(panel, toggle) {
  const body = panel.querySelector(".cs-body");
  let loaded = null;

  function load() {
    loaded ??= fetch("/language")
      .then((res) => res.json())
      .then((reference) => body.replaceChildren(...renderReference(reference)))
      .catch(() => {
        loaded = null;
        body.replaceChildren(el("p", "cs-error", panel.dataset.unreachable));
      });
    return loaded;
  }

  function setOpen(open) {
    panel.classList.toggle("is-open", open);
    panel.inert = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) load();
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

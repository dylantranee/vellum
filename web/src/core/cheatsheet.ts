// What the "Syntax" panel lists. Every language word comes from GET /language.
import type { AttributeReference, LanguageReference } from "../shared/api.ts";

export interface CheatLine {
  code: string;
  /** What takes the attribute, when not every element does. */
  on?: string;
  /** A list to choose from, not something to type as it is. */
  choices?: true;
}

export interface CheatSection {
  title: string;
  lines: CheatLine[];
}

const choices = (words: readonly string[]): CheatLine => ({ code: words.join(" | "), choices: true });

function statementLines({ forms, theme_targets: elements }: LanguageReference): CheatLine[] {
  const arrow = Object.keys(forms).filter((kind) => isArrow(kind, forms));
  const order = new Set([...elements, ...arrow, ...Object.keys(forms)]);
  return [...order].flatMap((kind) => forms[kind] ?? []).map((code) => ({ code }));
}

// The one kind that is not a keyword of its own form.
const isArrow = (kind: string, forms: Record<string, string[]>): boolean => !forms[kind]?.[0].startsWith(kind);

function attributeLines({ attributes, forms, theme_targets: elements }: LanguageReference): CheatLine[] {
  const takers = new Map<string, { attribute: AttributeReference; kinds: string[] }>();
  const longestFirst = Object.entries(attributes).sort(([, a], [, b]) => b.length - a.length);
  for (const [, list] of longestFirst) {
    for (const attribute of list) takers.set(attribute.name, takers.get(attribute.name) ?? { attribute, kinds: [] });
  }
  for (const [kind, list] of Object.entries(attributes)) {
    for (const { name } of list) takers.get(name)?.kinds.push(kind);
  }
  const lines: CheatLine[] = [];
  const shared = new Map<string, { line: CheatLine; words: string[] }>();
  for (const { attribute, kinds } of takers.values()) {
    const { name, choices: words, example } = attribute;
    const everywhere = elements.every((kind) => kinds.includes(kind));
    const on = everywhere ? {} : { on: kinds.map((kind) => (isArrow(kind, forms) ? "arrow" : kind)).join(", ") };
    if (!words) {
      lines.push({ code: `${name}=${example?.startsWith('"') ? '"..."' : example}`, ...on });
      continue;
    }
    if (example) {
      lines.push({ code: `${name}=${words[0]}  ${name}=${example}`, ...on }, choices(words));
      continue;
    }
    const key = [on.on, ...words].join();
    const same = shared.get(key);
    if (same) {
      same.line.code += `  ${name}=${same.words.pop()}`;
      continue;
    }
    // From the end of the list, since the first shape is the one a container has anyway.
    const left = [...words];
    const line = { code: `${name}=${left.pop()}`, ...on };
    shared.set(key, { line, words: left });
    lines.push(line, choices(words));
  }
  return lines;
}

function placementLines({ placement: p }: LanguageReference): CheatLine[] {
  const examples = p.axis_examples ?? [];
  return [
    { code: [`${examples[0]} ${p.gap}=${p.gap_example}`, ...examples.slice(1)].join("  ") },
    choices(p.directions),
    choices(p.alignments),
    { code: p.axes.map((axis, i) => `${axis}: ${p.coordinate_examples?.[i]}`).join("  ") },
  ];
}

export function cheatSections(reference: LanguageReference): CheatSection[] {
  const { views } = reference;
  return [
    { title: "Statements", lines: statementLines(reference) },
    { title: "Attributes", lines: attributeLines(reference) },
    { title: "Placement", lines: placementLines(reference) },
    { title: "Views", lines: [...views.forms, `${views.hide} id`].map((code) => ({ code })) },
  ];
}

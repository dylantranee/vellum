// What the "Syntax" panel lists. Every language word comes from GET /language.
import type { AttributeReference, LanguageReference } from "../shared/api.ts";

export interface CheatLine {
  code: string;
  /** What takes the attributes below it. */
  heading?: true;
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

// What to type between the quotes, as "Name" says in the statements.
const PLACEHOLDERS: Readonly<Record<string, string>> = { desc: "Description", tech: "Technology" };

/** On one line, with a list of choices under the line it belongs to. */
function valueLines(attributes: readonly AttributeReference[]): CheatLine[] {
  const lines: CheatLine[] = [];
  let codes: string[] = [];
  const flush = (): void => {
    if (codes.length) lines.push({ code: codes.join("  ") });
    codes = [];
  };
  attributes.forEach(({ name, choices: words, example }, i) => {
    if (!words) {
      codes.push(`${name}=${example?.startsWith('"') ? `"${PLACEHOLDERS[name] ?? "..."}"` : example}`);
      return;
    }
    const sameChoices = (other: AttributeReference | undefined): boolean => other?.choices?.join() === words.join();
    // From the end of the list, since the first shape is the one a container has anyway.
    const nth = attributes.slice(0, i).filter(sameChoices).length;
    if (example) flush();
    codes.push(...(example ? [`${name}=${words[0]}`, `${name}=${example}`] : [`${name}=${words.at(-1 - nth)}`]));
    if (sameChoices(attributes[i + 1])) return;
    flush();
    lines.push(choices(words));
  });
  flush();
  return lines;
}

const plural = (kind: string): string => `${kind.charAt(0).toUpperCase()}${kind.slice(1)}s`;

function attributeLines({ attributes, forms, theme_targets: elements }: LanguageReference): CheatLine[] {
  const everywhere = (name: string): boolean =>
    elements.every((kind) => attributes[kind]?.some((attribute) => attribute.name === name));
  const group = (title: string, list: readonly AttributeReference[]): CheatLine[] =>
    list.length ? [{ code: title, heading: true }, ...valueLines(list)] : [];
  const shared = (attributes[elements[0] ?? ""] ?? []).filter(({ name }) => everywhere(name));
  return [
    ...group("Any element", shared),
    ...Object.entries(attributes).flatMap(([kind, list]) =>
      group(
        plural(isArrow(kind, forms) ? "arrow" : kind),
        list.filter(({ name }) => !everywhere(name) || isArrow(kind, forms)),
      ),
    ),
  ];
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

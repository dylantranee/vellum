// The JSON the playground's server sends: GET /example, GET /language and
// POST /compile. These mirror the FastAPI adapter's responses; the language words
// themselves arrive as data and never appear here.

export interface ExampleResponse {
  source: string;
}

/** `choices` are the words it takes; with an `example` it takes other values too. */
export interface AttributeReference {
  name: string;
  choices: string[] | null;
  /** As written in source. */
  example: string | null;
}

export interface PlacementReference {
  directions: string[];
  alignments: string[];
  gap: string;
  axes: string[];
  gap_example: string | null;
  /** One per axis, in the order of axes. */
  axis_examples: string[] | null;
  /** One per axis, in the order of axes. */
  coordinate_examples: string[] | null;
  /** The statement keywords that take placement. */
  statements: string[];
}

/** `holds` maps a statement to the keywords allowed inside. */
export interface BlockReference {
  open: string;
  close: string;
  holds: Record<string, string[]>;
}

/** `kinds` maps each view kind to the keyword of the scope it takes. */
export interface ViewReference {
  keyword: string;
  kinds: Record<string, string | null>;
  hide: string;
  /** The attributes of an arrow line inside a view. */
  sides: AttributeReference[];
  forms: string[];
}

export interface LanguageReference {
  statements: string[];
  /** By statement keyword, plus one for the arrow. */
  attributes: Record<string, AttributeReference[]>;
  placement: PlacementReference;
  relationship_arrow: string;
  theme_targets: string[];
  blocks: BlockReference;
  /** The statements that only stand inside a block. */
  nested: string[];
  views: ViewReference;
  /** How each key of `attributes` is written, for a reader. */
  forms: Record<string, string[]>;
}

/** `line` and `col` are 1-based, and 0 when there is no position. */
export interface SourceError {
  message: string;
  line: number;
  col: number;
  length?: number | null;
  snippet: string;
  suggestion: string | null;
  suggestion_line?: number | null;
  /** Shown instead of "did you mean", when the fix is not a near miss. */
  hint?: string | null;
}

/** An underline and a tooltip, never a problem row. */
export interface SourceNote {
  message: string;
  line: number;
  col: number;
  length?: number | null;
}

/** `line` and `col` are 0 when there is no position. */
export interface SourceWarning {
  message: string;
  line: number;
  col: number;
  length?: number | null;
  snippet: string;
}

/** Keyed by what they count. */
export type DiagramSummary = Record<string, number>;

export interface Drawing {
  key: string;
  label: string;
  svg: string;
  summary: DiagramSummary;
}

/** 200: one drawing per view, in the order of the source. */
export interface CompileSuccess {
  drawings: Drawing[];
  warnings: SourceWarning[];
}

/** 422 (the source does not compile) or 400 (the request is malformed). */
export interface CompileFailure {
  errors: SourceError[];
  notes?: SourceNote[];
}

export type CompileResponse = CompileSuccess | CompileFailure;

let language: Promise<LanguageReference> | null = null;

/** Fetched once and shared; a failed fetch is tried again on the next call. */
export function fetchLanguage(): Promise<LanguageReference> {
  language ??= fetchJson<LanguageReference>("/language").catch((error: unknown) => {
    language = null;
    throw error;
  });
  return language;
}

export async function fetchJson<T>(input: RequestInfo, init?: RequestInit): Promise<T> {
  const res = await fetch(input, init);
  return (await res.json()) as T;
}

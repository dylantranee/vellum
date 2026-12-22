// The JSON the playground's server sends: GET /example, GET /language and
// POST /compile. These mirror the FastAPI adapter's responses; the language words
// themselves arrive as data and never appear here.

/** GET /example */
export interface ExampleResponse {
  source: string;
}

/** One attribute and its allowed values; `choices` is null when any value goes. */
export interface AttributeReference {
  name: string;
  choices: string[] | null;
  /** For a free-form attribute, an example value as written in source. */
  example: string | null;
}

/** The placement words, field by field as LanguageReference names them. */
export interface PlacementReference {
  directions: string[];
  alignments: string[];
  gap: string;
  axes: string[];
  gap_example: string | null;
  /** One example relation per axis, in the order of axes. */
  axis_examples: string[] | null;
  /** The statement keywords that take placement. */
  statements: string[];
}

/** The statements that hold others between `open` and `close`, keyed to the keywords allowed inside. */
export interface BlockReference {
  open: string;
  close: string;
  holds: Record<string, string[]>;
}

/** How a view is written: its kinds, each with the keyword of the scope it takes. */
export interface ViewReference {
  keyword: string;
  kinds: Record<string, string | null>;
  hide: string;
  /** The attributes of an arrow line inside a view. */
  sides: AttributeReference[];
}

/** GET /language: asdict(LanguageReference), built from the parser's own tables. */
export interface LanguageReference {
  statements: string[];
  /** Attribute lists keyed by statement keyword, plus one for the arrow. */
  attributes: Record<string, AttributeReference[]>;
  placement: PlacementReference;
  relationship_arrow: string;
  theme_targets: string[];
  blocks: BlockReference;
  /** The statements that only stand inside a block. */
  nested: string[];
  views: ViewReference;
}

/** One compile error; line and col are 1-based, and 0 when there is no position. */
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

/** Context for an error, at a token it concerns: an underline and a tooltip, never a problem row. */
export interface SourceNote {
  message: string;
  line: number;
  col: number;
  length?: number | null;
}

/** One warning, at the relationship it concerns; line and col are 0 when there is none. */
export interface SourceWarning {
  message: string;
  line: number;
  col: number;
  length?: number | null;
  snippet: string;
}

/** Counts of the compiled model, keyed by what they count. */
export type DiagramSummary = Record<string, number>;

/** One view's drawing. */
export interface Drawing {
  key: string;
  label: string;
  svg: string;
  summary: DiagramSummary;
}

/** POST /compile, 200: the drawings. `svg` and `summary` are the only one's. */
export interface CompileSuccess {
  drawings: Drawing[];
  svg: string;
  warnings: SourceWarning[];
  summary: DiagramSummary;
}

/** POST /compile, 422 (the source does not compile) or 400 (the request is malformed). */
export interface CompileFailure {
  errors: SourceError[];
  notes?: SourceNote[];
}

export type CompileResponse = CompileSuccess | CompileFailure;

let language: Promise<LanguageReference> | null = null;

/** GET /language, fetched once and shared; a failed fetch is tried again on the next call. */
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
